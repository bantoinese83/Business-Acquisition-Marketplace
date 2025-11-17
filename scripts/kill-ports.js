#!/usr/bin/env node

const { execSync } = require('child_process');
const colors = {
  reset: '\x1b[0m',
  red: '\x1b[31m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
};

const ports = [8000, 3000, 5432, 6379];
const portNames = {
  8000: 'Backend (Django)',
  3000: 'Frontend (Next.js)',
  5432: 'PostgreSQL',
  6379: 'Redis',
};

function killPort(port) {
  try {
    const pid = execSync(`lsof -ti:${port}`, { encoding: 'utf8', stdio: 'pipe' }).trim();
    if (pid) {
      execSync(`kill -9 ${pid}`, { stdio: 'pipe' });
      console.log(`${colors.green}✓${colors.reset} Killed process on port ${port} (${portNames[port] || 'Unknown'})`);
      return true;
    }
  } catch (error) {
    // Port is free
  }
  console.log(`${colors.yellow}○${colors.reset} Port ${port} (${portNames[port] || 'Unknown'}) is free`);
  return false;
}

function main() {
  const args = process.argv.slice(2);
  
  if (args.length > 0) {
    // Kill specific ports
    args.forEach(arg => {
      const port = parseInt(arg);
      if (isNaN(port)) {
        console.log(`${colors.red}✗${colors.reset} Invalid port: ${arg}`);
      } else {
        killPort(port);
      }
    });
  } else {
    // Kill all common ports
    console.log(`${colors.blue}Killing processes on common development ports...${colors.reset}\n`);
    ports.forEach(port => killPort(port));
    console.log(`\n${colors.green}Done!${colors.reset}`);
  }
}

main();

