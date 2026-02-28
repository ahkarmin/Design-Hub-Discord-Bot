"""
Commands module for DH Discord Bot

Contains all Discord bot commands that users can invoke.
Commands are registered with the bot client and use the features module for business logic.
"""

from discord.ext import commands, tasks
import logging
import os
import asyncio
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from transfer_qb_scripts.transfer_files import transfer_data_task
from server_clearance_scripts.clear_server import clear_server_task

# Get logger instance
logger = logging.getLogger('dh_bot')

# Timezone for all timestamps
local_tz = ZoneInfo("America/Los_Angeles")

# Channel IDs
isTesting = os.getenv('TESTING') == "True"
if (isTesting):
    guild_id = int(os.getenv('TEST_GUILD_ID'))
    files_channel_id = int(os.getenv('TEST_CHANNEL_ID'))
else:
    guild_id = int(os.getenv('MAIN_GUILD_ID'))
    files_channel_id = int(os.getenv('MAIN_FILES_CHANNEL_ID'))


def setup_commands(client):
    """
    Register all bot commands and scheduled tasks.
    
    Args:
        client: Discord bot client instance
        guild_id (int): Discord server ID where commands are allowed
        files_channel_id (int): Channel ID for files
    """
    
    # =====================================================
    # CUSTOM DECORATORS
    # =====================================================
    
    def guild_only(guild_id):
        """
        Decorator to restrict commands to a specific Discord guild.
        Calling this at the start of each command restrict the commands to only work in the specified discord server.
        
        Args:
            guild_id: The Discord server ID where command is allowed
            
        Returns:
            commands.check: Discord command check decorator
        """
        def predicate(ctx):
            return ctx.guild and ctx.guild.id == guild_id
        return commands.check(predicate)
    
    
    # =====================================================
    # AUTOMATED WORKFLOW
    # =====================================================
    
    @tasks.loop(hours=24)
    async def daily_task():
        """
        Scheduled task that runs every 24 hours to transfer files.
        
        Logs the next scheduled run time and executes the full transfer workflow
        (download, upload, cleanup).
        """
        now = datetime.now(local_tz)
        next_run = (now + timedelta(hours=24))
        logger.info("")

        ############# File Transfer Task #############
        logger.info("Next file transfer scheduled at %s", next_run)
        logger.info("Starting daily_transfer_data_task")
        await transfer_data_task(client, files_channel_id)
    
    
    # =====================================================
    # EVENT HANDLERS
    # =====================================================
    
    @client.event
    async def on_ready():
        """
        This is where the discord bot starts running.
        Event handler called when the bot successfully connects to Discord.
        
        Initializes the periodic transfer task at midnight and runs an initial
        transfer to ensure files are processed from day one.
        """

        logger.info("%s ready! \n", client.user.name)
        print('DH bot ready!', file=sys.__stdout__)

        # Calculate delay until next midnight
        now = datetime.now(local_tz)
        next_midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        delay_seconds = (next_midnight - now).total_seconds()
        logger.info("Scheduling daily tasks to start at %s\n", next_midnight)

        ############# File Transfer Task #############
        # Run initial transfer immediately
        await transfer_data_task(client, files_channel_id)
        logger.info("Completed initial transfer_files task \n")

        ############# Clear Server Task #############
        await clear_server_task(client)

        # Start automatic task loop at next midnight
        if not daily_task.is_running():
            await asyncio.sleep(delay_seconds)
            daily_task.start()
            logger.info("")
            logger.info("Started daily_task LOOP \n")
    
    
    # =====================================================
    # BOT COMMANDS
    # =====================================================
    
    @client.command()
    @guild_only(guild_id)
    async def transfer_files(ctx, day_range: int = 1):
        """
        Manually trigger the file transfer workflow.
        
        Downloads attachments, uploads them, and cleans up local files.
        This can be run on-demand without waiting for the scheduled 24-hour interval.
        
        Usage: DH.transfer_files
               DH.transfer_files [days]
        Args:
            day_range: Number of days to look back (default: 1)
        """
        logger.info("Manual transfer_files command invoked by %s", ctx.author)
        await transfer_data_task(client, files_channel_id, day_range)
        logger.info("Manual transfer_files command completed. \n")
        
        # Send a confirmation message in the discord channel the command was called.
        await ctx.send(" Files successfully transferred!")
    
    
    # FEATURE ADDED BY: Aqila Nasiry
    # PURPOSE: Allow manual reset of logs for new semesters
    @client.command()
    @guild_only(guild_id)
    async def reset_semester_log(ctx):
        """
        Reset the processed files log for a new semester.
        
        Usage: DH.reset_semester_log
        """
        # Get the log file path
        log_path = os.getenv('PROCESSED_LOG_PATH')

        # Clear the processed files log
        try:
            # Opening in 'w' mode and closing immediately clears the file
            with open(log_path, 'w') as f:
                pass 
            
            logger.info("Processed files log was reset manually by %s", ctx.author)
            await ctx.send(f"✅ Success: The log file has been cleaned for the new semester.")
            
        except FileNotFoundError:
            await ctx.send("❌ Log file not found. Nothing to delete.")
            logger.warning("Attempted to reset log but file not found: %s", log_path)
        except Exception as e:
            logger.error(f"Failed to reset log: {e}")
            await ctx.send(f"❌ An error occurred: {e}")

    @client.command()
    @guild_only(guild_id)
    async def hello(ctx):
        await ctx.send(f"Hello {ctx.author.display_name}")
