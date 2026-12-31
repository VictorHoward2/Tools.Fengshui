const path = require("node:path");

module.exports = {
  apps: [{
    name: "thienban",
    cwd: __dirname,
    script: path.join(__dirname, "app.py"),
    interpreter: path.join(__dirname, ".venv", "Scripts", "python.exe"),
    args: ["--production", "--port", "8790"],
    env: { PYTHONUTF8: "1" },
  }],
};
