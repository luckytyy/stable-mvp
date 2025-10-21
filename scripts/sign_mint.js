// sign_mint.js
const { ethers } = require("ethers");

if (process.argv.length < 6) {
  console.log("Usage: node sign_mint.js <privkey> <admin_addr> <to_addr> <amount> [timestamp]");
  process.exit(1);
}

const priv = process.argv[2];
const admin = process.argv[3];
const to = process.argv[4];
const amount = process.argv[5];
const timestamp = process.argv[6] || Math.floor(Date.now()/1000).toString();

const message = `${admin}|${to}|${amount}|${timestamp}`;

(async () => {
  const wallet = new ethers.Wallet(priv);
  // ethers.signMessage performs the same "personal_sign" behaviour
  const signature = await wallet.signMessage(message);
  console.log("message:", message);
  console.log("signature:", signature);
  console.log("timestamp:", timestamp);
})();
