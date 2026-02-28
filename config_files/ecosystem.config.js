module.exports = {
  apps : [{
    name   : "DH_Bot",
    script : "bot.py",
    interpreter: "/usr/bin/python3",
    log: "logs/discord.log",
    out_file: "logs/output.log",
    error_file: "logs/error.log",
  }]
}
