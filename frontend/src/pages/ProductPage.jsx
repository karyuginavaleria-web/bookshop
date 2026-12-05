
import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router'
import { fetchProduct, fetchProductsByCategory } from '../api.js'
import { useCart } from '../context/CartContext.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { defaultFilters, filtersToSearchParams } from '../utils/catalog.js'
import { formatPrice } from '../utils/format.js'
import { rememberProduct } from '../utils/recentlyViewed.js'

function ProductPage() {
  const { productId } = useParams()
  const { getQuantity, addToCart } = useCart()
  const [result, setResult] = useState({ productId: null, product: null, error: null })
  const [similar, setSimilar] = useState({ category: null, items: [], error: null })

  const loaded = result.productId === productId && result.product ? result.product : null
  const category = loaded ? loaded.category : null
  const loadedId = loaded ? loaded.id : null

  useDocumentTitle(loaded ? loaded.title : 'Книга')

  useEffect(() => {
    let ignore = false

    fetchProduct(productId)
      .then((product) => {
        if (!ignore) setResult({ productId, product, error: null })
      })
      .catch((error) => {
        if (!ignore) setResult({ productId, product: null, error })
      })

    return () => {
      ignore = true
    }
  }, [productId])

  useEffect(() => {
    if (!category) return

    let ignore = false

    fetchProductsByCategory(category)
      .then((items) => {
        if (!ignore) setSimilar({ category, items, error: null })
      })
      .catch((error) => {
        if (!ignore) setSimilar({ category, items: [], error: error.message })
      })

    return () => {
      ignore = true
    }
  }, [category])

  useEffect(() => {
    if (loadedId !== null) rememberProduct(loadedId)
  }, [loadedId])

  if (result.productId !== productId) {
    return <p className="empty">Загрузка книги…</p>
  }

  if (result.error) {
    return (
      <section className="details">
        <h2>{result.error.status === 404 ? 'Книга не найдена' : 'Ошибка загрузки'}</h2>
        {result.error.status !== 404 && <p className="error">{result.error.message}</p>}
        <Link to="/">← Вернуться в каталог</Link>
      </section>
    )
  }

  const product = result.product
  const inCart = getQuantity(product.id)
  const available = product.stock - inCart

  const categoryLink =
    '/?' +
    new URLSearchParams(
      filtersToSearchParams({ ...defaultFilters, category: product.category }),
    ).toString()

  const authors = Array.isArray(product.authors)
    ? product.authors.map((author) =>
        typeof author === 'string' ? author : author.name
      ).join(', ')
    : product.author || product.authors

  let similarBlock = null

  if (similar.category !== category) {
    similarBlock = <p className="empty">Загрузка похожих книг…</p>
  } else if (similar.error) {
    similarBlock = <p className="error">Не удалось загрузить похожие книги: {similar.error}</p>
  } else {
    const list = similar.items
      .filter((item) => String(item.id) !== productId)
      .slice(0, 3)

    if (list.length > 0) {
      similarBlock = (
        <div className="similar">
          <h3>Похожие книги</h3>
          <ul>
            {list.map((item) => (
              <li key={item.id}>
                <Link to={`/products/${item.id}`}>{item.title}</Link> —{' '}
                {formatPrice(item.price)}
              </li>
            ))}
          </ul>
        </div>
      )
    }
  }

  return (
    <section className="details">
      <nav className="breadcrumbs">
        <Link to="/">Каталог</Link> / <Link to={categoryLink}>{product.category}</Link> /{' '}
        <span>{product.title}</span>
      </nav>

      <div className="book-details">
        {product.cover && (
          <img
            src={product.cover}
            alt={`Обложка книги «${product.title}»`}
            className="product-cover"
          />
        )}

        <div>
          <span className="card-category">{product.category}</span>
          <h2>{product.title}</h2>

          {authors && <p><strong>Автор:</strong> {authors}</p>}
          {product.publisher && <p><strong>Издательство:</strong> {product.publisher}</p>}
          {product.year && <p><strong>Год издания:</strong> {product.year}</p>}
          {product.age_rating && <p><strong>Возрастное ограничение:</strong> {product.age_rating}</p>}

          <p>{product.description}</p>
          <p className="card-price">{formatPrice(product.price)}</p>

          {product.stock > 0 ? (
            <p className="card-stock">Осталось: {available} шт.</p>
          ) : (
            <p className="card-stock out">Нет в наличии</p>
          )}

          <button
            type="button"
            disabled={available <= 0}
            onClick={() => addToCart(product.id)}
          >
            В корзину
          </button>

          {inCart > 0 && (
            <p className="card-incart">
              В корзине: {inCart}. <Link to="/cart">Перейти в корзину</Link>
            </p>
          )}
        </div>
      </div>

      {similarBlock}
    </section>
  )
}

export default ProductPage
