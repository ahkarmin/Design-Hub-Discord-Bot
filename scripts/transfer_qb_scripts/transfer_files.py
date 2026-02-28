"""
Transfer Files feature module for DH Discord Bot

Contains the core business logic for file transfers and file management.
These functions are called by bot commands and scheduled tasks.
"""

import os
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import transfer_qb_scripts.uploader as uploader
import sys

class LoggerWriter:
    def __init__(self, logger, level):
        self.logger = logger
        self.level = level

    def write(self, message):
        if message.strip():
            self.logger.log(self.level, message.strip())

    def flush(self):
        pass  # Required to not generate errors

# Get logger instance
logger = logging.getLogger('dh_bot')

# Redirect stdout to logger. Make print statements in
# imported modules appear in discord.log.
sys.stdout = LoggerWriter(logger, logging.INFO)

# Timezone for all timestamps
local_tz = ZoneInfo("America/Los_Angeles")


# =====================================================
# UTILITY FUNCTIONS
# =====================================================

async def log_processed_files(file_name, time_sent):
    """
    Log a processed file to prevent re-processing.
    
    Appends file name and discord_sent_time to the processed log file to track which files
    have already been downloaded and uploaded.
    
    Args:
        file_name (str): Name of the processed file
        separator (str): Delimiter between filename and timestamp
        time_sent (datetime): Discord message timestamp when file was posted
    """
    separator = '////'  # Delimiter used to separate filename and timestamp in log
    log_dir = os.getenv('PROCESSED_LOG_PATH')
    with open(log_dir, "a") as f:
        log_file = f"{file_name}{separator}{time_sent}\n"
        f.write(log_file)
        log_file = log_file.rstrip("\n")
        logger.info("Logging %s -> %s", log_file, log_dir)


async def populate_attachments_from_file(file_path):
    """
    Read a list of previously processed files from log.
    
    Reads the processed log file and returns all files that have been
    previously downloaded to avoid duplicate processing.
    
    Args:
        file_path (str): Path to the processed files log
        
    Returns:
        list: List of processed file entries (filename + timestamp)
    """
    attachments = []
    try:
        with open(file_path, 'r') as file:
            readFile = file.readline().rstrip('\n')
            while readFile != '':
                attachments.append(readFile)
                readFile = file.readline().rstrip('\n')
    except FileNotFoundError as e:
        logger.info("%s not found.\n", file_path)
    return attachments


# =====================================================
# FILE TRANSFER FUNCTIONS
# =====================================================

async def download_attachments_task(client, channel_id, day_range_to_read=1):
    """
    Download all attachments from the channel within date range.
    
    Fetches messages from the specified channel within the last N days, downloads
    attachments that haven't been processed before, and logs them to prevent
    re-downloading.

    If day_range_to_read is 0 or negative, it will fetch all attachments in the channel history.

    Notes:
    - processed_files.log has all the logs of what files are already uploaded, and 
    this is where the logging happens. The separator '////' also comes from here.
    
    Args:
        client: Discord bot client instance
        channel_id (int): Channel ID for files
        day_range_to_read (int): Number of days to look back (default: 1 = last day)
    """
    logger.info("")
    logger.info("Start DOWNLOADS!")
    
    # Fetch the target channel
    await client.wait_until_ready()
    channel = client.get_channel(channel_id)
    if channel is None:
        try:
            channel = await client.fetch_channel(channel_id)
        except Exception as e:
            logger.error(f"Could not fetch channel: {e}")
            return

    # Set up download directory
    try:
        dump_dir = os.getenv('DUMP_DIR')
        os.makedirs(dump_dir, exist_ok=True)
        attach_dir = os.getenv('DUMP_ATTACHMENTS_DIR')
        os.makedirs(attach_dir, exist_ok=True)
    except PermissionError:
        logger.error("Permission denied creating dump or attachments directory.")
        return

    # Load list of already-processed files to avoid duplicates
    processed_files_log_dir = os.getenv("PROCESSED_LOG_PATH")
    processed_files = await populate_attachments_from_file(processed_files_log_dir)

    # Calculate date range for message retrieval (last N days)
    if (day_range_to_read > 0):
        END_DATE = datetime.now(local_tz)
        START_DATE = (END_DATE - timedelta(days=day_range_to_read)).replace(hour=0, minute=0, second=0, microsecond=0)
    else:
        # If day_range_to_read is 0 or negative, set START_DATE to a default value (e.g., 1 year ago)
        END_DATE = None
        START_DATE = None
    logger.info('Date range Start=%s END=%s', START_DATE, END_DATE)

    # Download attachments from messages in the date range
    attach_count = 0
    async for message in channel.history(limit=None, after=START_DATE, before=END_DATE, oldest_first=True):
        message_time = message.created_at.astimezone(local_tz)
        if message.attachments:
            # Process each attachment in the message
            for attach in message.attachments:
                # Create unique file identifier (filename + timestamp)
                file = f"{attach.filename}////{message_time}"
                if file in processed_files:
                    # Skip files that have already been processed
                    logger.info("%s has already been uploaded. Skipping...", file)
                else:
                    # Download the attachment
                    path = os.path.join(attach_dir, f"{os.path.basename(attach.filename)}")
                    try:
                        await attach.save(path)
                        logger.info("Saving %s -> %s", attach.filename, path)
                        await log_processed_files(attach.filename, message_time)
                        attach_count += 1
                    except Exception as e:
                        logger.error(f"Failed to save {attach.filename}: {e}")
                
    logger.info("attach_count: %s", attach_count)
    logger.info("Finished download_attachments_task \n")


async def empty_folder(path):
    """
    Delete all files under a directory (used for cleanup after upload).
    
    Traverses the provided directory recursively and removes files only.
    Directories are preserved and never deleted.
    
    Args:
        path (str): Directory path to empty
    """
    logger.info("")
    logger.info("Start CLEANUP!")

    if not os.path.exists(path):
        logger.warning("Cleanup path does not exist: %s", path)
        return

    if not os.path.isdir(path):
        logger.warning("Cleanup path is not a directory: %s", path)
        return

    deleted_count = 0
    for root, _, files in os.walk(path):
        for file_name in files:
            file_path = os.path.join(root, file_name)
            try:
                os.remove(file_path)
                deleted_count += 1
                logger.info("Local: Deleted %s", file_path)
            except FileNotFoundError:
                logger.warning("File not found during cleanup. Skipped: %s", file_path)
            except PermissionError:
                logger.error("Permission denied deleting file: %s", file_path)
            except OSError as e:
                logger.error("Failed to delete file %s: %s", file_path, e)

    logger.info("Cleanup complete. Deleted %s files from %s", deleted_count, path)


async def transfer_data_task(client, files_channel_id, day_range=1):
    """
    Execute the complete file transfer workflow.
    
    Orchestrates three main steps:
    1. Download attachments from the channel
    2. Upload downloaded files via external script
    3. Clean up local download directory
    
    Args:
        client: Discord bot client instance
        files_channel_id (int): Channel ID for files
        day_range (int): Number of days to look back for new files (default: 1)
    """
    # Step 1: Download attachments from Discord channel
    try:
        await download_attachments_task(client, files_channel_id, day_range)
    except Exception as e:
        logger.exception("Error in periodic download task: %s", e)

    # Step 2: Upload downloaded files using external script.
    try:
        uploader.main()
    except Exception:
        logger.exception("Failed Uploads.")

    # Step 3: Clean up local download directory
    attach_dir = os.getenv('DUMP_DIR')
    await empty_folder(attach_dir)
