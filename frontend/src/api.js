const API_URL = import.meta.env.VITE_API_URL ?? ''

const UNAVAILABLE = 'Сервер недоступен. Проверьте, что запущен Django: python manage.py runserver'

function errorMessage(data) {
  if (typeof data.detail === 'string') {
    return data.detail
  }
  return Object.entries(data)
    .map(([field, messages]) => `${field}: ${[].concat(messages).join(' ')}`)
    .join('; ')
}

async function request(path, { method = 'GET', body } = {}) {
  let response
  try {
    response = await fetch(API_URL + path, {
      method,
      headers: body === undefined ? {} : { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new Error(UNAVAILABLE)
  }
  if (response.status === 502) {
    throw new Error(UNAVAILABLE)
  }
  if (!response.ok) {
    let message = `Сервер ответил ошибкой ${response.status}`
    try {
      message = errorMessage(await response.json()) || message
    } catch {
      // тело ответа не JSON: оставляем общее сообщение
    }
    const error = new Error(message)
    error.status = response.status
    throw error
  }
  return response.json()
}

export function fetchProducts() {
  return request('/api/catalog/products/')
}

export function fetchProduct(id) {
  return request(`/api/catalog/products/${id}/`)
}

// у Django-API нет отбора по категории, фильтруем уже загруженный список
export async function fetchProductsByCategory(category) {
  const products = await fetchProducts()
  return products.filter((product) => product.category === category)
}

export function createOrder(order) {
  return request('/api/orders/', { method: 'POST', body: order })
}

export function fetchOrder(id) {
  return request(`/api/orders/${id}/`)
}