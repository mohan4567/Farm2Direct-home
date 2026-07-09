import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    username: "", email: "", phone_number: "", password: "", confirm_password: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register(form);
      navigate("/dashboard");
    } catch (err) {
      const data = err.response?.data;
      setError(data ? Object.values(data).flat().join(" ") : "Registration failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto px-6 py-16">
      <div className="glass rounded-2xl p-8">
        <h1 className="font-display text-2xl font-bold mb-6 text-center">Create Your Account</h1>
        {error && <p className="text-red-500 text-sm mb-4">{error}</p>}
        <form onSubmit={handleSubmit} className="space-y-4">
          <input required placeholder="Username" className="w-full border rounded-lg px-4 py-2"
            value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} />
          <input type="email" required placeholder="Email" className="w-full border rounded-lg px-4 py-2"
            value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <input placeholder="Phone Number" className="w-full border rounded-lg px-4 py-2"
            value={form.phone_number} onChange={(e) => setForm({ ...form, phone_number: e.target.value })} />
          <input type="password" required placeholder="Password" className="w-full border rounded-lg px-4 py-2"
            value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          <input type="password" required placeholder="Confirm Password" className="w-full border rounded-lg px-4 py-2"
            value={form.confirm_password} onChange={(e) => setForm({ ...form, confirm_password: e.target.value })} />
          <button className="btn-primary w-full" disabled={loading}>{loading ? "Creating account..." : "Register"}</button>
        </form>
        <p className="text-sm text-center mt-4">
          Already have an account? <Link to="/login" className="text-farm-green font-medium">Login</Link>
        </p>
      </div>
    </div>
  );
}
