import { Link, useSearchParams } from 'react-router'
import CatalogStatus from '../components/CatalogStatus.jsx'
import Filters from '../components/Filters.jsx'
import ProductList from '../components/ProductList.jsx'
import { useCatalog } from '../context/CatalogContext.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import {
  PAGE_SIZE,
  filterProducts,
  filtersFromSearchParams,
  filtersToSearchParams,
  parsePage,
  sortProducts,
} from '../utils/catalog.js'
import { loadRecent } from '../utils/recentlyViewed.js'

function CatalogPage() {
  const { products, status } = useCatalog()
  const [searchParams, setSearchParams] = useSearchParams()

  useDocumentTitle('Каталог')

  const filters = filtersFromSearchParams(searchParams)
  const categories = [...new Set(products.map((product) => product.category))].toSorted()
  const visibleProducts = sortProducts(filterProducts(products, filters), filters.sort)

  const totalPages = Math.max(1, Math.ceil(visibleProducts.length / PAGE_SIZE))
  const page = Math.min(parsePage(searchParams.get('page')), totalPages)
  const pageProducts = visibleProducts.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)

  const recentProducts = loadRecent()
    .map((id) => products.find((product) => product.id === id))
    .filter((product) => product !== undefined)

  function updateFilter(name, value) {
    const nextFilters = { ...filters, [name]: value }
    // номер страницы в адрес не попадает: при смене фильтра возвращаемся на первую
    setSearchParams(filtersToSearchParams(nextFilters), { replace: name === 'query' })
  }

  function goToPage(number) {
    setSearchParams({
      ...filtersToSearchParams(filters),
      ...(number > 1 ? { page: String(number) } : {}),
    })
  }

  if (status !== 'success') {
    return <CatalogStatus />
  }

  return (
    <>
      {recentProducts.length > 0 && (
        <section className="recent">
          <strong>Вы смотрели: </strong>
          {recentProducts.map((product, index) => (
            <span key={product.id}>
              {index > 0 && ', '}
              <Link to={`/products/${product.id}`}>{product.title}</Link>
            </span>
          ))}
        </section>
      )}

      <Filters
        filters={filters}
        categories={categories}
        onChange={updateFilter}
        onReset={() => setSearchParams({})}
      />
      <p className="found">
        Найдено {visibleProducts.length} из {products.length}
      </p>
      <ProductList products={pageProducts} onReset={() => setSearchParams({})} />

      {totalPages > 1 && (
        <nav className="pagination">
          {Array.from({ length: totalPages }, (_, index) => index + 1).map((number) => (
            <button
              key={number}
              type="button"
              className={number === page ? '' : 'secondary'}
              aria-current={number === page ? 'page' : undefined}
              onClick={() => goToPage(number)}
            >
              {number}
            </button>
          ))}
        </nav>
      )}
    </>
  )
}

export default CatalogPage