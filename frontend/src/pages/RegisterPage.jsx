
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

function RegisterPage() {
  const navigate = useNavigate()
  const [form, setForm] = useState({
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    birth_date: '',
    password: '',
  })
  const [error, setError] = useState('')

  function update(event) {
    setForm({ ...form, [event.target.name]: event.target.value })
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')

    try {
      const response = await fetch('/api/auth/register/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      })

      const data = await response.json()
      if (!response.ok) throw new Error(JSON.stringify(data))

      navigate('/login')
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <section className="details">
      <h2>Регистрация</h2>
      <form onSubmit={handleSubmit}>
        {[
          ['username', 'Логин'],
          ['email', 'Электронная почта'],
          ['first_name', 'Имя'],
          ['last_name', 'Фамилия'],
          ['birth_date', 'Дата рождения'],
          ['password', 'Пароль'],
        ].map(([name, label]) => (
          <label key={name} style={{ display: 'block', marginBottom: 12 }}>
            {label}
            <input
              style={{ display: 'block', width: '100%', marginTop: 5 }}
              name={name}
              type={name === 'password' ? 'password' : name === 'birth_date' ? 'date' : name === 'email' ? 'email' : 'text'}
              value={form[name]}
              onChange={update}
              required
            />
          </label>
        ))}
        {error && <p className="error">{error}</p>}
        <button type="submit">Зарегистрироваться</button>
      </form>
      <p>Уже есть аккаунт? <Link to="/login">Войти</Link></p>
    </section>
  )
}

export default RegisterPage
