export type Role = 'buyer' | 'seller'

export interface AuthData {
  token: string
  username: string
  role: Role
}

export interface Category {
  id: number
  name: string
  slug: string
}

export interface Product {
  id: number
  name: string
  slug: string
  description: string
  brand: string
  mrp: string
  discount_percent: string
  final_price: string
  stock: number
  image: string | null
  is_active: boolean
  category: Category
  seller: string
}

export interface CartItem {
  id: number
  product: Product
  quantity: number
  subtotal: string
}

export interface Cart {
  id: number
  items: CartItem[]
  total_price: string
}
