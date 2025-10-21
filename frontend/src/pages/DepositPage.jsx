import { useState } from "react";
import { api } from "../api";
import FormInput from "../components/FormInput";

export default function DepositPage() {
  const [userId, setUserId] = useState("");
  const [fiat_amount, setAmount] = useState("");
  const [to_address, setToAddress] = useState("");

  const [txHash, setTxHash] = useState("");

  const handleDeposit = async () => {
    const { data } = await api.deposit({ user_id: userId, fiat_amount:Number(fiat_amount),to_address:to_address });
    setTxHash(data.tx_hash || "Deposit submitted!");
  };

  return (
    <div className="p-6">
      <h2 className="text-2xl mb-4 font-bold">Deposit Tokens</h2>
      <FormInput label="User ID" value={userId} onChange={setUserId} />
      <FormInput label="Amount" value={fiat_amount} onChange={setAmount} />
      <FormInput label="to_address" value={to_address} onChange={setToAddress} />

      <button onClick={handleDeposit} className="bg-green-600 text-white px-4 py-2 rounded">
        Deposit
      </button>
      {txHash && <p className="mt-3 text-blue-700">Result: {txHash}</p>}
    </div>
  );
}
