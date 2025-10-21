import { Link } from "react-router-dom";

export default function NavBar() {
  return (
    <nav style={{
      backgroundColor: '#1f2937',
      color: 'white',
      padding: '1.25rem 2rem',
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center',
      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
    }}>
      <h1 style={{
        fontSize: '1.5rem',
        fontWeight: 'bold',
        background: 'linear-gradient(to right, #60a5fa, #a855f7)',
        WebkitBackgroundClip: 'text',
        WebkitTextFillColor: 'transparent'
      }}>
        Stable MVP Dashboard
      </h1>
      <div style={{
        display: 'flex',
        gap: '2rem'
      }}>
        <Link 
          to="/deposit" 
          style={{
            padding: '0.5rem 1rem',
            borderRadius: '0.5rem',
            fontWeight: '500',
            transition: 'all 0.3s'
          }}
          onMouseOver={(e) => {
            e.target.style.backgroundColor = '#374151';
            e.target.style.color = '#93c5fd';
          }}
          onMouseOut={(e) => {
            e.target.style.backgroundColor = 'transparent';
            e.target.style.color = 'white';
          }}
        >
          Deposit
        </Link>
        <Link 
          to="/mint" 
          style={{
            padding: '0.5rem 1rem',
            borderRadius: '0.5rem',
            fontWeight: '500',
            transition: 'all 0.3s'
          }}
          onMouseOver={(e) => {
            e.target.style.backgroundColor = '#374151';
            e.target.style.color = '#93c5fd';
          }}
          onMouseOut={(e) => {
            e.target.style.backgroundColor = 'transparent';
            e.target.style.color = 'white';
          }}
        >
          Mint
        </Link>
        <Link 
          to="/redeem" 
          style={{
            padding: '0.5rem 1rem',
            borderRadius: '0.5rem',
            fontWeight: '500',
            transition: 'all 0.3s'
          }}
          onMouseOver={(e) => {
            e.target.style.backgroundColor = '#374151';
            e.target.style.color = '#86efac';
          }}
          onMouseOut={(e) => {
            e.target.style.backgroundColor = 'transparent';
            e.target.style.color = 'white';
          }}
        >
          Redeem
        </Link>
        <Link 
          to="/approve" 
          style={{
            padding: '0.5rem 1rem',
            borderRadius: '0.5rem',
            fontWeight: '500',
            transition: 'all 0.3s'
          }}
          onMouseOver={(e) => {
            e.target.style.backgroundColor = '#374151';
            e.target.style.color = '#fde047';
          }}
          onMouseOut={(e) => {
            e.target.style.backgroundColor = 'transparent';
            e.target.style.color = 'white';
          }}
        >
          Approve
        </Link>
        <Link 
          to="/transaction" 
          style={{
            padding: '0.5rem 1rem',
            borderRadius: '0.5rem',
            fontWeight: '500',
            transition: 'all 0.3s'
          }}
          onMouseOver={(e) => {
            e.target.style.backgroundColor = '#374151';
            e.target.style.color = '#fca5a5';
          }}
          onMouseOut={(e) => {
            e.target.style.backgroundColor = 'transparent';
            e.target.style.color = 'white';
          }}
        >
          Transactions
        </Link>
      </div>
    </nav>
  );
}