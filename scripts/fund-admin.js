const { ethers } = require("ethers");

async function fundAdmin() {
  // 连接到 Ganache
  const provider = new ethers.JsonRpcProvider("http://localhost:8545");
  
  // Ganache 默认账户 #0 (有大量 ETH)
  const funderPrivateKey = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80";
  const funder = new ethers.Wallet(funderPrivateKey, provider);
  
  // 管理员地址 (相同账户，但我们要确认余额)
  const adminAddress = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266";
  
  console.log("检查账户余额...");
  const balance = await provider.getBalance(adminAddress);
  console.log(`管理员地址: ${adminAddress}`);
  console.log(`当前余额: ${ethers.formatEther(balance)} ETH`);
  
  if (balance > 0n) {
    console.log("✓ 账户已有足够余额，无需充值");
    return;
  }
  
  // 如果需要充值（从其他账户）
  console.log("\n尝试从 Ganache 账户 #1 充值...");
  const account1PrivateKey = "0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d";
  const account1 = new ethers.Wallet(account1PrivateKey, provider);
  
  const account1Balance = await provider.getBalance(account1.address);
  console.log(`账户 #1 (${account1.address}) 余额: ${ethers.formatEther(account1Balance)} ETH`);
  
  if (account1Balance > ethers.parseEther("10")) {
    console.log("\n发送 100 ETH 到管理员账户...");
    const tx = await account1.sendTransaction({
      to: adminAddress,
      value: ethers.parseEther("100")
    });
    
    console.log(`交易已发送: ${tx.hash}`);
    await tx.wait();
    console.log("✓ 充值成功！");
    
    const newBalance = await provider.getBalance(adminAddress);
    console.log(`新余额: ${ethers.formatEther(newBalance)} ETH`);
  }
}

fundAdmin()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
