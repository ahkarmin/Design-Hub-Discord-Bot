"""
Server Clearance Feature module for DH discord bot

Contains the core functions to clear channels in Design Hub discord server.
"""

import os
import logging
import json
import discord
from dotenv import set_key
from zoneinfo import ZoneInfo

# Get logger instance
logger = logging.getLogger('dh_bot')

# Timezone for all timestamps
local_tz = ZoneInfo("America/Los_Angeles")

# =====================================================
# UTILITY FUNCTIONS
# =====================================================

# How to figure out how many channels are in the discord server.

# =====================================================
# SERVER CLEARANCE FUNCTIONS
# =====================================================
async def get_attachments_size(channel):
    total_message_size = 0
    total_attach_size = 0
    async for msg in channel.history(limit=None):
        # Calculate Message size
        message_size_kb = len(msg.content.encode('utf-8')) / 1024
        total_message_size += message_size_kb

        # Calculate Attachments size
        for att in msg.attachments:
            total_attach_size += att.size

    total_size_mb = (total_message_size + total_attach_size) / 1024
    total_attach_size_mb = total_attach_size / 1024
    logger.info(f"Estimated {total_size_mb:.2f} MB for channel content.")
    logger.info(f"Attachments size: {total_attach_size_mb:.2f} MB")

    return int(total_attach_size_mb)

# TODO: Implement the attachment download feature, and attachment filtering feature.
async def export_channel_content(channel, storage_path):
    # Search for Checkpoint
    env_path = os.getenv('SECRET_ENV_PATH')

    # last_message_id = os.getenv('LAST_MESSAGE_ID')
    # # If the LAST_MESSAGE_ID is not created in .env.shared
    # if last_message_id is None:
    #     # Add comment for checkpoint in .env.shared
    #     with open(env_path, "a") as file:
    #         file.write("\n# Server Clearance Checkpoint \n")
        
    #     set_key(env_path, "LAST_MESSAGE_ID", 'None')
    #     last_message_id = 'None'
    
    # # If LAST_MESSAGE_ID is created, but assigned with "None" string.
    # if last_message_id == 'None':
    #     last_message_id = None
    # else:
    #     last_message_id = discord.Object(id=int(last_message_id))

    # Figure out attachment size.
    attach_size = await get_attachments_size(channel)

    # Read the messages from channel in discord and store them as json.
    has_messages_processed = False
    with open(storage_path, "a", encoding="utf-8") as f:
        async for msg in channel.history(limit=None, oldest_first=True): # , before=last_message_id):
            if (not has_messages_processed):
                has_messages_processed = True
            record = {
                "author_name": msg.author.name,
                "content": msg.content,
                "created_at": msg.created_at.astimezone(local_tz).isoformat(),
            }
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

            # last_message_id = msg.id
    
    # if (not has_messages_processed):
    #     last_message_id = last_message_id.id

    # set_key(env_path, "LAST_MESSAGE_ID", str(last_message_id))
    # logger.info(f"Last Message ID: {last_message_id}")
    logger.info(f"Channel Content exported to JSON!")


async def clear_server_task(client):
    logger.info("")
    logger.info("Start clear server task!")

    # Fetch Channel
    # TODO: Will modify to fetch multiple specified channels at once.
    target_channel_id = os.getenv("MAIN_TARGET_CHANNEL_ID")
    target_channel = client.get_channel(target_channel_id)
    if target_channel is None:
        try:
            target_channel = await client.fetch_channel(target_channel_id)
        except Exception as e:
            logger.error(f"Could not fetch channel: {e}")
            return
    
    # Create dump directory if it doesn't exist
    dump_dir = os.getenv('DUMP_DIR')
    os.makedirs(dump_dir, exist_ok=True)

    storage_path = os.path.join(dump_dir, "channel_data.json")
    await export_channel_content(target_channel, storage_path)
