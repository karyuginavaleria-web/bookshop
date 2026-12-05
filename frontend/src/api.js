
const API_URL = import.meta.env.VITE_API_URL || ''

async function request(path, options = {}) {
  async function send(access) {
    return fetch(`${API_URL}${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
        ...(access ? { Authorization: `Bearer ${access}` } : {}),
      },
    })
  }

  let access = localStorage.getItem('access')
  let response = await send(access)

  // Если access-токен истёк — обновляем его
  if (response.status === 401) {
    const refresh = localStorage.getItem('refresh')

    if (refresh) {
      const refreshResponse = await fetch('/api/auth/token/refresh/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh }),
      })

      if (refreshResponse.ok) {
        const tokens = await refreshResponse.json()

        localStorage.setItem('access', tokens.access)
        access = tokens.access
        response = await send(access)
      } else {
        localStorage.removeItem('access')
        localStorage.removeItem('refresh')
      }
    }
  }

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    const message = data.detail || data.error ||
      Object.values(data).flat().join(' ') ||
      'Ошибка запроса к серверу'

    throw new Error(message)
  }

  return data
}

// КАТАЛОГ

function adaptBook(book) {
  return {
    ...book,
    category: book.genre,
    image: book.cover,
    author: Array.isArray(book.authors)
      ? book.authors.map((author) =>
          typeof author === 'string' ? author : author.name
        ).join(', ')
      : book.authors,
  }
}

export async function fetchProducts() {
  const data = await request('/api/catalog/books/')
  const books = Array.isArray(data) ? data : data.results ?? []
  return books.map(adaptBook)
}

export async function fetchProduct(id) {
  const book = await request(`/api/catalog/books/${id}/`)
  return adaptBook(book)
}

export async function fetchProductsByCategory(category) {
  const products = await fetchProducts()
  return products.filter((product) => product.category === category)
}

// АВТОРИЗАЦИЯ

export async function registerUser(userData) {
  return request('/api/auth/register/', {
    method: 'POST',
    body: JSON.stringify(userData),
  })
}

export async function fetchCurrentUser() {
  return request('/api/auth/me/')
}

// ЗАКАЗЫ

export function createOrder(order) {
  return request('/api/orders/', {
    method: 'POST',
    body: JSON.stringify(order),
  })
}

export function fetchOrders() {
  return request('/api/orders/')
}

export function fetchOrder(id) {
  return request(`/api/orders/${id}/`)
}

export function cancelOrder(id) {
  return request(`/api/orders/${id}/cancel/`, {
    method: 'POST',
  })
}
