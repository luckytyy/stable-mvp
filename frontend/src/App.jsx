// import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
// import NavBar from "./components/NavBar";
// import MintPage from "./pages/MintPage";
// import RedeemPage from "./pages/RedeemPage";
// import ApprovePage from "./pages/ApprovePage";
// import TransactionsPage from "./pages/TransactionsPage";

// export default function App() {
//   return (
//     <BrowserRouter>
//       <NavBar />
//       <Routes>
//         <Route path="/" element={<Navigate to="/mint" />} />
//         <Route path="/mint" element={<MintPage />} />
//         <Route path="/redeem" element={<RedeemPage />} />
//         <Route path="/approve" element={<ApprovePage />} />
//         <Route path="/transactions" element={<TransactionsPage />} />
//       </Routes>
//     </BrowserRouter>
//   );
// }
// src/App.jsx
import React from "react";
import Navbar from "./components/Navbar";

export default function App({ children }) {
  return (
    <div className="app-container min-h-screen bg-gray-50 text-gray-900">
      <Navbar />
      <main className="p-6">{children}</main>
    </div>
  );
}
