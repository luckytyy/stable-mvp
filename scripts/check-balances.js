const { ethers } = require("ethers");

async function checkAccounts() {
  const provider = new ethers.JsonRpcProvider("http://localhost:8545");
  
  console.log("Ganache 测试账户信息:\n");
  
  const accounts = [
    { name: "Account #0 (Admin)", pk: "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80" },
    { name: "Account #1 (User)", pk: "0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d" },
    { name: "Account #2", pk: "0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a" },
  ];
  
  for (const acc of accounts) {
    const wallet = new ethers.Wallet(acc.pk, provider);
    const balance = await provider.getBalance(wallet.address);
    console.log(`${acc.name}`);
    console.log(`  地址: ${wallet.address}`);
    console.log(`  余额: ${ethers.formatEther(balance)} ETH`);
    console.log("");
  }
}

checkAccounts()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
