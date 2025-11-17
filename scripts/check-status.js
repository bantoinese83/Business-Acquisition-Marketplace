#!/usr/bin/env node

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const colors = {
  reset: '\x1b[0m',
  red: '\x1b[31m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
};

function checkPort(port, name) {
  try {
    execSync(`lsof -ti:${port}`, { encoding: 'utf8', stdio: 'pipe' });
    return { active: true, name };
  } catch {
    return { active: false, name };
  }
}

function checkFile(filepath, name) {
  const exists = fs.existsSync(filepath);
  return { exists, name };
}

function checkDir(dirpath, name) {
  const exists = fs.existsSync(dirpath) && fs.statSync(dirpath).isDirectory();
  return { exists, name };
}

function main() {
  console.log(`${colors.blue}╔════════════════════════════════════════╗${colors.reset}`);
  console.log(`${colors.blue}║  Service Status Check                   ║${colors.reset}`);
  console.log(`${colors.blue}╚════════════════════════════════════════╝${colors.reset}\n`);

  // Check ports
  console.log(`${colors.yellow}Ports:${colors.reset}`);
  const ports = [
    checkPort(8000, 'Backend (Django)'),
    checkPort(3000, 'Frontend (Next.js)'),
    checkPort(5432, 'PostgreSQL'),
    checkPort(6379, 'Redis'),
  ];
  
  ports.forEach(({ active, name }) => {
    const icon = active ? `${colors.green}✓` : `${colors.red}✗`;
    const status = active ? 'Active' : 'Free';
    console.log(`  ${icon}${colors.reset} ${name.padEnd(25)} - ${status}`);
  });

  console.log(`\n${colors.yellow}Environment:${colors.reset}`);
  const envChecks = [
    checkFile('.env', '.env file'),
    checkDir('backend/venv', 'Backend venv'),
    checkDir('frontend/node_modules', 'Frontend node_modules'),
  ];

  envChecks.forEach(({ exists, name }) => {
    const icon = exists ? `${colors.green}✓` : `${colors.red}✗`;
    console.log(`  ${icon}${colors.reset} ${name}`);
  });

  // Check Docker
  console.log(`\n${colors.yellow}Docker:${colors.reset}`);
  try {
    execSync('docker ps', { encoding: 'utf8', stdio: 'pipe' });
    const containers = execSync('docker-compose ps --services 2>/dev/null || echo ""', {
      encoding: 'utf8',
      stdio: 'pipe',
    }).trim();
    
    if (containers) {
      console.log(`  ${colors.green}✓${colors.reset} Docker is running`);
      const services = containers.split('\n').filter(s => s);
      if (services.length > 0) {
        console.log(`  ${colors.blue}  Active services: ${services.join(', ')}${colors.reset}`);
      }
    } else {
      console.log(`  ${colors.yellow}○${colors.reset} Docker is available but no services running`);
    }
  } catch {
    console.log(`  ${colors.red}✗${colors.reset} Docker not available`);
  }

  console.log(`\n${colors.blue}Quick Commands:${colors.reset}`);
  console.log(`  make dev          - Start all development servers`);
  console.log(`  make kill-ports   - Kill all processes on common ports`);
  console.log(`  make status       - Show this status again`);
  console.log(`  make help         - Show all available commands\n`);
}

main();

