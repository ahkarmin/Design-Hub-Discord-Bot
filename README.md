# Design Hub Discord Bot

A Python-based Discord bot that automates task management for the Design Hub Discord server. This bot streamlines workflows by handling file transfers, backups, and other administrative tasks.

![DH Bot in Server](README%20Assets/DH_bot.png)

---

## 🎯 Overview

The Design Hub Discord Bot is designed to automate repetitive tasks in the Discord server. Currently, the bot's primary feature is automatically transferring file submissions from Discord channels to Google Drive, ensuring all content is properly archived and accessible.

**Key Capabilities:**
- Automated daily file transfers from Discord to Google Drive
- Manual on-demand transfers with customizable date ranges
- Duplicate detection to prevent redundant uploads
- Comprehensive logging and error handling

---

## ✨ Features

### File Transfer

Automatically transfers files from a Discord channel to Google Drive based on specified date ranges.

#### How It Works

1. **Files are uploaded to Discord**
   
   Users submit their files as attachments in the designated Discord channel.
   
   ![Discord file uploads](README%20Assets/files%20uploaded%20to%20discord.png)

2. **Bot detects and processes files**
   
   The bot monitors the channel and identifies new attachments within the specified date range. Files are downloaded locally for processing.

3. **Files are uploaded to Google Drive**
   
   After downloading, the bot automatically uploads all files to the Discord Bot Google Drive folder, organizing them appropriately.
   
   ![Google Drive upload confirmation](README%20Assets/files%20transferred%20to%20Google%20Drive.png)

4. **Confirmation and logging**
   
   All transferred files are logged to prevent duplicate processing in future runs.
   
   ![Files logged](README%20Assets/files%20logged.png)

   The whole bot process is also logged in discord.log for debugging purposes.

   ![process logged](README%20Assets/discord.log%20initial.png)

#### Available Commands

**`DH.transfer_files [days]`**
- Manually trigger a file transfer for the last N days (default: 1 day)
- Example: `T.transfer_files 7` transfers files from the last 7 days

**`DH.reset_semester_log`**
- Clears the processed files log for a new semester
- Allows previously transferred files to be reprocessed if needed

#### Automated Behavior

The bot runs automatically every midnight (Pacific Time) to transfer files from the previous day. This ensures:
- No manual intervention required for daily operations
- All submissions are captured without missing any
- Consistent backup schedule

---

## 🚀 Coming Soon

Additional features are currently in development and will be added to enhance the bot's capabilities:

- **Feature :** Clear Discord Channels

---

## 💻 Technical Details

**Built With:**
- Python 3
- discord.py - Discord API wrapper
- Google Drive API - Cloud storage integration

**Command Prefix:** `DH.`

**Supported File Types:** All Discord attachment types (images, documents, videos, etc.)

---

## 📸 Screenshots

<details>
<summary>View Automated Processing</summary>

### Files Ready for Automated Transfer
![Discord uploads awaiting transfer](README%20Assets/discord%20document%20waiting%20for%20auto%20download.png)
![Discord uploads awaiting transfer](README%20Assets/discord%20uploads%2002:17.png)

### Successful Daily Transfers
![Files transferred to Google Drive](README%20Assets/Google%20Drive%20upload.png)

</details>

---

## 🔧 Developer Information

<details>
<summary>Setup and deployment details</summary>

### Requirements

- Python 3.9+
- Dependencies listed in [config_files/requirements.txt](config_files/requirements.txt)

### Quick Start

#### Install dependencies
```bash
pip3 install -r config_files/requirements.txt
```

#### Go to config_files/ and create .env.secret
```bash
DISCORD_TOKEN=

# DH_IDs
MAIN_GUILD_ID=
MAIN_FILES_CHANNEL_ID=
MAIN_TARGET_CHANNEL_ID=

# Testing IDs
TEST_GUILD_ID=
TEST_CHANNEL_ID=
```

#### Run the bot
```bash
python3 scripts/bot.py
```

### Project Structure

```
Design Hub Discord Bot/
├── scripts/
│   ├── bot.py                      # Main bot entry point
│   ├── commands.py                 # Command handlers and events
│   ├── transfer_qb_scripts/
│   │   ├── transfer_files.py       # Transfer files 
│   │   └── uploader.py             # Upload to Google Drive
│   ├── server_clearance_scripts/
│   │   └── clear_server.py         # Clear_channels
├── config_files/
│   ├── .env.secret                 # Bot tokens and IDs (not in repo)
│   ├── .env.shared                 # Shared configuration
│   ├── requirements.txt            # Python dependencies
│   └── ecosystem.config.js         # PM2 configuration
├── data_files/
│   ├── logs/                       # Bot activity logs
│   └── dump/                       # Temporary file storage
└── README Assets/                  # Documentation images
```

### Deployment

The bot runs 24/7 using PM2 process manager on the ARC power server:

```bash
pm2 start config_files/ecosystem.config.js
pm2 restart DH_Bot
pm2 status
```

</details>
