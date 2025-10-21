// src/main.jsx
import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import App from "./App";
import Transaction from "./pages/TransactionsPage";
// import Dashboard from "./pages/Dashboard";
import Approve from "./pages/ApprovePage";

import MintPage from "./pages/MintPage";
import RedeemPage from "./pages/RedeemPage";
import Deposit from "./pages/DepositPage";

import "./index.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <Router>
      <App>
        <Routes>
          <Route path="/transaction" element={<Transaction />} />
          <Route path="/deposit" element={<Deposit />} />
          <Route path="/approve" element={<Approve />} />
          <Route path="/mint" element={<MintPage />} />
          <Route path="/redeem" element={<RedeemPage />} />
        </Routes>
      </App>
    </Router>
  </React.StrictMode>
);
