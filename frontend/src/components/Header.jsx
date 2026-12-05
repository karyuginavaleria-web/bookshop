import { Link, NavLink } from 'react-router'
import { useCart } from '../context/CartContext.js'
import { useCatalog } from '../context/CatalogContext.js'
import { formatPrice } from '../utils/format.js'

function Header() {
  const { count, total } = useCart()
  const { products } = useCatalog()
  const inStockCount = products.filter((product) => product.stock > 0).length

  return (
    <header className="header">
      <div>
        <Link to="/" className="brand">
          ТехноМаркет
        </Link>
        {products.length > 0 && (
          <p>
            Товаров в каталоге: {products.length}, в наличии: {inStockCount}
          </p>
        )}
      </div>
      <nav className="nav">
        <NavLink to="/" end>
          Каталог
        </NavLink>
        <NavLink to="/cart">
          {count > 0 ? `Корзина: ${count} шт. на ${formatPrice(total)}` : 'Корзина'}
        </NavLink>
      </nav>
    </header>
  )
}

export default Header