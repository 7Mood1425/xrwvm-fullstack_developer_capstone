import React, { useState } from "react";

export default function Register() {
  const [form, setForm] = useState({
    userName: "",
    firstName: "",
    lastName: "",
    email: "",
    password: ""
  });
  const [message, setMessage] = useState("");

  async function submit(e) {
    e.preventDefault();

    try {
      const response = await fetch("/djangoapp/register", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(form)
      });

      const data = await response.json();

      if (data.status === "Authenticated") {
        sessionStorage.setItem("username", data.userName);
        window.location.href = "/dealers";
      } else {
        setMessage(data.message || "Registration failed");
      }
    } catch {
      setMessage("Server unavailable");
    }
  }

  return (
    <main style={{maxWidth: 450, margin: "60px auto", padding: 24}}>
      <h2>Register</h2>
      <form onSubmit={submit}>
        {Object.keys(form).map(key => (
          <input
            key={key}
            placeholder={key}
            type={key === "password" ? "password" :
                  key === "email" ? "email" : "text"}
            value={form[key]}
            required
            style={{display: "block", width: "100%", padding: 10, margin: "12px 0"}}
            onChange={e => setForm({...form, [key]: e.target.value})}
          />
        ))}
        <button type="submit">Register</button>
        <p>{message}</p>
      </form>
      <a href="/login">Already registered? Login</a>
    </main>
  );
}
