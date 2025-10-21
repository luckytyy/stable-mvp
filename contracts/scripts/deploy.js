// scripts/deploy.js
const hre = require("hardhat");

async function main() {
  const [deployer] = await hre.ethers.getSigners();
  console.log("Deploying contracts with:", deployer.address);

  const USDC = await hre.ethers.getContractFactory("USDCMock");
  const usdc = await USDC.deploy("USD Coin Mock", "USDCM"); // 自动等待部署完成
  console.log("USDCMock deployed to:", await usdc.getAddress());

  const MINTER = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("MINTER_ROLE"));
  const tx = await usdc.grantRole(MINTER, deployer.address);
  await tx.wait();
  console.log("Granted MINTER_ROLE to deployer:", deployer.address);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
