import { useState } from "react";
import { api } from "../api";
import FormInput from "../components/FormInput";

export default function ApprovePage() {
  const [redeemId, setRedeemId] = useState("");
  const [approver, setApprover] = useState("");
  const [result, setResult] = useState("");

  const handleApprove = async () => {
    const { data } = await api.approve({ redeem_id: Number(redeemId), approver });
    setResult(`Approved: ${data.status} | Tx: ${data.tx_hash}`);
  };

  return (
    <div className="p-6">
      <h2 className="text-2xl mb-4 font-bold">Approve Redeem</h2>
      <FormInput label="Redeem ID" value={redeemId} onChange={setRedeemId} />
      <FormInput label="Approver" value={approver} onChange={setApprover} />
      <button onClick={handleApprove} className="bg-orange-600 text-white px-4 py-2 rounded">
        Approve
      </button>
      {result && <p className="mt-3 text-green-700">{result}</p>}
    </div>
  );
}
