import { useState } from "react";
import { api } from "../api";
import FormInput from "../components/FormInput";

export default function RedeemPage() {
  const [userId, setUserId] = useState("");
  const [fromAddress, setFromAddress] = useState("");
  const [amount, setAmount] = useState("");
  const [response, setResponse] = useState(null);

  const handleRedeem = async () => {
    const { data } = await api.redeem({ user_id: userId, from_address: fromAddress, amount });
    setResponse(data);
  };

  return (
    <div className="p-6">
      <h2 className="text-2xl mb-4 font-bold">Redeem Tokens</h2>
      <FormInput label="User ID" value={userId} onChange={setUserId} />
      <FormInput label="From Address" value={fromAddress} onChange={setFromAddress} />
      <FormInput label="Amount" value={amount} onChange={setAmount} />
      <button onClick={handleRedeem} className="bg-blue-600 text-white px-4 py-2 rounded">
        Redeem
      </button>
      {response && (
        <div className="mt-3">
          <p>Status: {response.status}</p>
          <p>Tx Hash: {response.tx_hash}</p>
        </div>
      )}
    </div>
  );
}
