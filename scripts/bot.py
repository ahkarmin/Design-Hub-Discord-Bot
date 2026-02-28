#!/usr/bin/env python3
"""
Discord Bot for Design Hub - Main Entry Point

The DH Discord Bot automates tasks and manages the DH discord server,
making work easier for the staff.

Available Features:
- quality_blogs_transfer: Downloads quality blogs and uploads them to Google Drive

Notes:
.env file contains the bot token and all data file directories.

Environment variables required:
    - DISCORD_TOKEN: Bot authentication token
    - DH_GUILD_ID: Discord server ID
    - DH_QUALITY_BLOGS_CHANNEL_ID: Channel ID for quality blogs
    - DISCORD_LOG_PATH: Path to Discord bot logs
    - PROCESSED_LOG_PATH: Path to processed files log
    - DUMP_DIR: Path to download directory
"""

# =====================================================
# IMPORTS - Standard Library & Third Party
# =====================================================

import discord
from discord.ext import commands
from dotenv import load_dotenv
import logging
import os


# =====================================================
# CONFIGURATION & ENVIRONMENT SETUP
# =====================================================

# Load environment variables BEFORE importing local modules
# This ensures all environment variables are available when commands.py is imported
load_dotenv("config_files/.env.secret")
load_dotenv("config_files/.env.shared")


# =====================================================
# IMPORTS - Local Modules
# =====================================================

# Local module imports (done after env vars are loaded)
from commands import setup_commands


# =====================================================
# BOT CONFIGURATION
# =====================================================

# Discord bot credentials and configuration
token = os.getenv('DISCORD_TOKEN')


# =====================================================
# LOGGING SETUP
# =====================================================

# Create logs directory if it doesn't exist
log_dir = os.getenv('LOGS_DIR')
os.makedirs(log_dir, exist_ok=True)

# Configure file logging
discord_log_path = os.getenv('DISCORD_LOG_PATH')
handler = logging.FileHandler(filename=discord_log_path, encoding='utf-8', mode='w')
formatter = logging.Formatter('%(asctime)s %(levelname)s %(name)s: %(message)s')
handler.setFormatter(formatter)

# Initialize logger for the bot
logger = logging.getLogger('dh_bot')
logger.setLevel(logging.INFO)
logger.addHandler(handler)


# =====================================================
# DISCORD BOT INITIALIZATION
# =====================================================

# Configure bot intents (permissions for what events bot receives)
intents = discord.Intents.default()
intents.message_content = True  # Required to read message content
intents.members = True  # Required to get member info

# Create bot client with command prefix
# To use commands in a discord channel, add the T. prefix in front.
# Ex. T.transfer_quality_blogs
client = commands.Bot(command_prefix='DH.', intents=intents)


# =====================================================
# SETUP COMMANDS & EVENT HANDLERS
# =====================================================

# Register all commands and event handlers from commands module
setup_commands(client)


# =====================================================
# BOT STARTUP
# =====================================================

if __name__ == "__main__":
    """Start the Discord bot with configured logging."""
    client.run(token, log_handler=handler, log_level=logger.level)
