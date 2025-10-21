import { useEffect, useState } from "react";
import { api } from "../api";

export default function TransactionsPage() {
  const [logs, setLogs] = useState([]);

  useEffect(() => {
    api.listTransactions().then((res) => setLogs(res.data));
  }, []);

  return (
    <div className="p-6">
      <h2 className="text-2xl mb-4 font-bold">Transaction Logs</h2>
      <table className="w-full border">
        <thead>
          <tr className="bg-gray-100">
            <th>ID</th>
            <th>Action</th>
            <th>Tx Hash</th>
            <th>Detail</th>
            <th>Created At</th>
          </tr>
        </thead>
        <tbody>
          {logs.map((l) => (
            <tr key={l.id} className="border-t">
              <td>{l.id}</td>
              <td>{l.action}</td>
              <td>{l.tx_hash}</td>
              <td>{l.detail}</td>
              <td>{l.created_at}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
