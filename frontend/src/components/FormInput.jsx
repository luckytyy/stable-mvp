export default function FormInput({ label, value, onChange, type = "text" }) {
    return (
      <div className="mb-3">
        <label className="block mb-1 font-semibold">{label}</label>
        <input
          type={type}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          className="border border-gray-300 rounded w-full p-2"
        />
      </div>
    );
  }
  