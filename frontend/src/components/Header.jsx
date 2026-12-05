
import { Link, NavLink } from 'react-router'
import { useCart } from '../context/CartContext.js'
import { useCatalog } from '../context/CatalogContext.js'
import { useAuth } from '../context/AuthContext.jsx'
import { formatPrice } from '../utils/format.js'

function Header() {
  const { count, total } = useCart()
  const { products } = useCatalog()
  const { user, logout } = useAuth()

  const inStock = products.filter((product) => product.stock > 0).length

  return (
    <header className="header">
      <div className="header-inner">
        <Link to="/" className="logo">
          <span className="logo-icon">📚</span>
          <span>Книжный мир</span>
        </Link>

        <div className="catalog-info">
          <span>Книг в каталоге: {products.length}</span>
          <span>В наличии: {inStock}</span>
        </div>

        <nav className="nav">
  <NavLink to="/">Каталог книг</NavLink>
  <NavLink to="/cart">Корзина ({count})</NavLink>
  {user && <NavLink to="/my-orders">Мои заказы</NavLink>}
</nav>

        <div className="auth-links">
          {user ? (
            <>
              <span>Привет, {user.username}!</span>
              <button type="button" onClick={logout}>Выйти</button>
            </>
          ) : (
            <>
              <Link to="/login">Войти</Link>
              <Link to="/register">Регистрация</Link>
            </>
          )}
        </div>

        {count > 0 && (
          <div className="cart-total">{formatPrice(total)}</div>
        )}
      </div>
    </header>
  )
}

export default Header
