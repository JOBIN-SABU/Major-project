import { useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { Link, Navigate, Route, Routes, useNavigate } from 'react-router-dom'
import {
  Bell, Calculator, CircleHelp, ClipboardList, CloudSun, FlaskConical,
  Home, Leaf, LogOut, MapPin, Minus, Package, Plus, Search, ShoppingCart,
  Sprout, Store, Trash2, UploadCloud, UserRound, Video,
} from 'lucide-react'
import api from './api'
import type { AuthData, Cart, Category, Product, Role } from './types'

function savedAuth(): AuthData | null {
  const token = localStorage.getItem('krishiplus_token')
  const username = localStorage.getItem('krishiplus_username')
  const role = localStorage.getItem('krishiplus_role') as Role | null
  return token && username && role ? { token, username, role } : null
}

function formatPrice(value: string) {
  return `₹${Number(value).toLocaleString('en-IN', { maximumFractionDigits: 2 })}`
}

function imageUrl(image: string | null) {
  if (!image) return ''
  return image.startsWith('http') ? image : `http://127.0.0.1:8000${image}`
}

function Layout({ auth, cartCount, onLogout, children }: { auth: AuthData | null; cartCount: number; onLogout: () => void; children: ReactNode }) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Link className="brand" to="/"><span className="brand-mark"><ShoppingCart /></span><strong>Krishi Plus</strong></Link>
        <nav className="side-nav">
          <Link className="active" to="/"><Home /> <span>Home</span></Link>
          <Link to="/"><Video /> <span>Clips</span></Link>
          <Link to="/"><Store /> <span>Mandi Bhav</span></Link>
          <Link to="/"><Calculator /> <span>Calculator</span></Link>
          <Link to="/"><FlaskConical /> <span>Soil Test</span></Link>
          <Link to="/cart"><ShoppingCart /> <span>Cart</span>{cartCount > 0 && <b className="side-count">{cartCount}</b>}</Link>
          <Link to="/"><ClipboardList /> <span>Orders</span></Link>
          <Link to="/"><CircleHelp /> <span>FAQs</span></Link>
          {auth?.role === 'seller' && <Link to="/seller"><Store /> <span>Seller Center</span></Link>}
          {auth && <Link to="/crop-doctor"><Sprout /> <span>Crop Doctor</span></Link>}
        </nav>
      </aside>
      <section className="workspace">
        <header className="main-header">
          <button className="location-button"><MapPin /><strong>Bhopal</strong><span>▾</span></button>
          <div className="header-actions">
            {auth ? (
              <>
                <button className="icon-button profile-button" title={auth.username}><UserRound /></button>
                <button className="icon-button" onClick={onLogout} title="Logout"><LogOut /></button>
              </>
            ) : <Link className="login-button" to="/login">Login</Link>}
            <button className="icon-button notification-button" title="Notifications"><Bell /><b /></button>
          </div>
        </header>
        <main className="page-content">{children}</main>
      </section>
    </div>
  )
}

function AuthPage({ mode, onAuth }: { mode: 'login' | 'signup'; onAuth: (data: AuthData) => void }) {
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [role, setRole] = useState<Role>('buyer')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  async function submit(event: FormEvent) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      const payload = mode === 'signup' ? { username, email, password, role } : { username, password }
      const response = await api.post(`/${mode === 'signup' ? 'signup' : 'login'}/`, payload)
      onAuth(response.data)
      navigate('/')
    } catch (err: unknown) {
      const data = (err as { response?: { data?: Record<string, unknown> } }).response?.data
      setError(typeof data?.error === 'string' ? data.error : 'Could not complete this request.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="auth-page">
      <div className="auth-card">
        <Link className="brand" to="/"><span className="brand-mark"><Leaf /></span>Krishi<span>Plus</span></Link>
        <h1>{mode === 'login' ? 'Welcome back' : 'Create your account'}</h1>
        <p>{mode === 'login' ? 'Sign in to manage your farm essentials.' : 'Join the agricultural marketplace.'}</p>
        <form onSubmit={submit}>
          <label>Username<input value={username} onChange={(e) => setUsername(e.target.value)} required /></label>
          {mode === 'signup' && <label>Email address<input type="email" value={email} onChange={(e) => setEmail(e.target.value)} /></label>}
          <label>Password<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required /></label>
          {mode === 'signup' && <fieldset><legend>I want to</legend><div className="role-options">
            <button type="button" className={role === 'buyer' ? 'active' : ''} onClick={() => setRole('buyer')}><ShoppingCart />Buy products</button>
            <button type="button" className={role === 'seller' ? 'active' : ''} onClick={() => setRole('seller')}><Store />Sell products</button>
          </div></fieldset>}
          {error && <div className="error">{error}</div>}
          <button className="button full" disabled={loading}>{loading ? 'Please wait...' : mode === 'login' ? 'Log in' : 'Create account'}</button>
        </form>
        <p className="auth-switch">{mode === 'login' ? 'New here?' : 'Already have an account?'} <Link to={mode === 'login' ? '/signup' : '/login'}>{mode === 'login' ? 'Create account' : 'Log in'}</Link></p>
      </div>
    </section>
  )
}

function Marketplace({ addToCart, auth }: { addToCart: (id: number) => Promise<void>; auth: AuthData | null }) {
  const [products, setProducts] = useState<Product[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([api.get('/categories/'), api.get('/products/')])
      .then(([categoryData, productData]) => {
        setCategories(categoryData.data.results || categoryData.data)
        setProducts(productData.data.results || productData.data)
      })
      .finally(() => setLoading(false))
  }, [])

  const visible = products.filter((product) =>
    (!category || product.category.slug === category) &&
    (!search || `${product.name} ${product.brand}`.toLowerCase().includes(search.toLowerCase()))
  )

  return (
    <>
      <div className="search-box"><Search /><input placeholder="Search crops, products..." value={search} onChange={(e) => setSearch(e.target.value)} /></div>
      <section className="weather-panel">
        <div><p>GOOD EVENING, KISAN!</p><div className="temperature"><strong>23°C</strong><span>Haze</span></div><b className="humidity">💧 43% Humidity</b></div>
        <div className="weather-icon"><CloudSun /></div>
      </section>
      <section className="category-section">
        <h1>Shop by Category</h1>
        <div className="category-grid">
          {[
            ['Fungicides', '🧴', 'Protect your crops'],
            ['Insecticides', '🧪', 'Control insects and pests'],
            ['Plant Growth Promoters', '🌱', 'Enhance plant growth'],
            ['Herbicides', '🌿', 'Eliminate weeds'],
            ['Fertilizers', '🧲', 'Boost crop growth'],
          ].map(([name, icon, description]) => (
            <button className="category-card" key={name} onClick={() => setCategory(categories.find((item) => item.name === name)?.slug || '')}>
              <span className="category-illustration">{icon}</span>
              <strong>{name}</strong>
              <small>{description}</small>
            </button>
          ))}
        </div>
      </section>
      <section className="shop-section">
        {loading ? <div className="loading">Loading marketplace...</div> : <div className="product-grid">{visible.map((product) => (
          <article className="product-card" key={product.id}>
            <div className="product-image">{imageUrl(product.image) ? <img src={imageUrl(product.image)} alt={product.name} /> : <Package />}</div>
            <div className="product-body"><span className="category-label">{product.category.name}</span><h2>{product.name}</h2><p>{product.brand || 'Agriculture essential'}</p>
              <div className="product-footer"><strong>{formatPrice(product.final_price)}</strong>{auth ? <button disabled={product.stock < 1} onClick={() => void addToCart(product.id)}><Plus /> Add</button> : <Link className="small-link" to="/login">Log in to add</Link>}</div>
            </div>
          </article>
        ))}</div>}
        {!loading && visible.length === 0 && <div className="empty-state"><Package /><h2>No products found</h2><p>Try another search or category.</p></div>}
      </section>
    </>
  )
}

function CartPage({ cart, refreshCart }: { cart: Cart | null; refreshCart: () => Promise<void> }) {
  const [address, setAddress] = useState('')
  const [payment, setPayment] = useState('cod')
  const [message, setMessage] = useState('')

  async function update(itemId: number, action: 'increase' | 'decrease' | 'remove') {
    await api.post(`/cart/update/${itemId}/`, { action })
    await refreshCart()
  }

  async function checkout(event: FormEvent) {
    event.preventDefault()
    try {
      await api.post('/checkout/', { shipping_address: address, payment_method: payment })
      await refreshCart()
      setMessage('Order placed successfully!')
    } catch (err: unknown) {
      setMessage((err as { response?: { data?: { error?: string } } }).response?.data?.error || 'Checkout failed.')
    }
  }

  if (!cart?.items.length) return <section className="cart-page empty-state"><ShoppingCart /><h1>Your cart is empty</h1><Link className="button" to="/">Browse products</Link></section>

  return (
    <section className="cart-page">
      <div><span className="eyebrow">Your basket</span><h1>Shopping cart</h1><div className="cart-items">{cart.items.map((item) => (
        <article className="cart-item" key={item.id}>
          <div className="cart-thumb">{imageUrl(item.product.image) ? <img src={imageUrl(item.product.image)} alt="" /> : <Package />}</div>
          <div className="cart-info"><h2>{item.product.name}</h2><p>{formatPrice(item.product.final_price)} each</p></div>
          <div className="quantity"><button onClick={() => void update(item.id, 'decrease')}><Minus /></button><b>{item.quantity}</b><button onClick={() => void update(item.id, 'increase')}><Plus /></button></div>
          <strong>{formatPrice(item.subtotal)}</strong><button className="remove" onClick={() => void update(item.id, 'remove')}><Trash2 /></button>
        </article>
      ))}</div></div>
      <form className="checkout-card" onSubmit={checkout}>
        <h2>Checkout</h2><label>Shipping address<textarea value={address} onChange={(e) => setAddress(e.target.value)} required /></label>
        <label>Payment method<select value={payment} onChange={(e) => setPayment(e.target.value)}><option value="cod">Cash on delivery</option><option value="upi">UPI</option><option value="card">Card</option><option value="netbanking">Net banking</option></select></label>
        <div className="total"><span>Total</span><strong>{formatPrice(cart.total_price)}</strong></div>
        {message && <div className={message.includes('successfully') ? 'success' : 'error'}>{message}</div>}
        <button className="button full">Place order</button>
      </form>
    </section>
  )
}

function CropDoctor() {
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState('')
  const [result, setResult] = useState<{ disease: string; confidence: number } | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function analyze(event: FormEvent) {
    event.preventDefault()
    if (!file) return
    setLoading(true)
    setError('')
    const form = new FormData()
    form.append('image', file)
    try {
      const response = await api.post('/crop-doctor/', form)
      setResult({ disease: response.data.disease, confidence: response.data.confidence })
    } catch {
      setError('The diagnosis could not be completed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="crop-page">
      <div className="crop-heading"><span className="eyebrow"><Sprout /> AI crop care</span><h1>Crop Doctor</h1><p>Upload a leaf image to detect common potato and tomato diseases.</p></div>
      <div className="crop-workspace">
        <form className="upload-card" onSubmit={analyze}>
          <label className="drop-zone">{preview ? <img src={preview} alt="Selected crop" /> : <><UploadCloud /><strong>Drop or choose a leaf image</strong><span>JPG or PNG</span></>}
            <input type="file" accept="image/*" onChange={(e) => { const selected = e.target.files?.[0]; if (selected) { setFile(selected); setPreview(URL.createObjectURL(selected)) } }} />
          </label>
          {error && <div className="error">{error}</div>}<button className="button full" disabled={!file || loading}>{loading ? 'Analyzing...' : 'Diagnose crop'}</button>
        </form>
        <div className="diagnosis-card">{result ? <><span className="result-icon"><Leaf /></span><small>Likely diagnosis</small><h2>{result.disease.replaceAll('___', ' — ').replaceAll('_', ' ')}</h2><strong>{result.confidence}% confidence</strong></> : <><Sprout /><h2>Ready for an image</h2><p>The result and confidence will appear here.</p></>}</div>
      </div>
    </section>
  )
}

function SellerPage() {
  const [products, setProducts] = useState<Product[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [message, setMessage] = useState('')

  useEffect(() => {
    Promise.all([api.get('/seller/products/'), api.get('/categories/')]).then(([productData, categoryData]) => {
      setProducts(productData.data.results || productData.data)
      setCategories(categoryData.data.results || categoryData.data)
    })
  }, [])

  async function addProduct(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    try {
      await api.post('/seller/products/', new FormData(form))
      setMessage('Product published.')
      form.reset()
      const response = await api.get('/seller/products/')
      setProducts(response.data.results || response.data)
    } catch (err: unknown) {
      setMessage((err as { response?: { data?: { detail?: string } } }).response?.data?.detail || 'Could not publish product.')
    }
  }

  return (
    <section className="seller-page">
      <div className="page-heading"><div><span className="eyebrow"><Store /> Seller center</span><h1>Your products</h1></div></div>
      <div className="seller-layout">
        <form className="seller-form" onSubmit={addProduct}>
          <h2>List a new product</h2>
          <label>Name<input name="name" required /></label><label>Slug<input name="slug" required /></label><label>Description<textarea name="description" /></label>
          <div className="form-row"><label>Brand<input name="brand" /></label><label>Category<select name="category_id" required>{categories.map((category) => <option key={category.id} value={category.id}>{category.name}</option>)}</select></label></div>
          <div className="form-row"><label>MRP<input name="mrp" type="number" step="0.01" required /></label><label>Stock<input name="stock" type="number" required /></label><label>Discount<input name="discount_percent" type="number" step="0.01" defaultValue="0" /></label></div>
          <label>Image<input name="image" type="file" accept="image/*" /></label>{message && <div className="success">{message}</div>}<button className="button full">Publish product</button>
        </form>
        <div className="seller-products">{products.map((product) => <article key={product.id}><div className="seller-thumb">{imageUrl(product.image) ? <img src={imageUrl(product.image)} alt="" /> : <Package />}</div><div><h2>{product.name}</h2><p>{product.stock} in stock</p></div><strong>{formatPrice(product.final_price)}</strong></article>)}</div>
      </div>
    </section>
  )
}

export default function App() {
  const [auth, setAuth] = useState<AuthData | null>(savedAuth())
  const [cart, setCart] = useState<Cart | null>(null)
  const cartCount = cart?.items.reduce((sum, item) => sum + item.quantity, 0) || 0

  async function refreshCart() {
    if (!auth) return
    try { setCart((await api.get('/cart/')).data) } catch { setCart(null) }
  }

  useEffect(() => { if (auth) void refreshCart() }, [auth])

  function onAuth(data: AuthData) {
    localStorage.setItem('krishiplus_token', data.token)
    localStorage.setItem('krishiplus_username', data.username)
    localStorage.setItem('krishiplus_role', data.role)
    setAuth(data)
  }

  function logout() {
    api.post('/logout/').catch(() => undefined).finally(() => { localStorage.clear(); setAuth(null); setCart(null) })
  }

  async function addToCart(productId: number) {
    if (!auth) { window.location.href = '/login'; return }
    setCart((await api.post(`/cart/add/${productId}/`)).data)
  }

  return (
    <Layout auth={auth} cartCount={cartCount} onLogout={logout}>
      <Routes>
        <Route path="/" element={<Marketplace auth={auth} addToCart={addToCart} />} />
        <Route path="/login" element={auth ? <Navigate to="/" /> : <AuthPage mode="login" onAuth={onAuth} />} />
        <Route path="/signup" element={auth ? <Navigate to="/" /> : <AuthPage mode="signup" onAuth={onAuth} />} />
        <Route path="/cart" element={auth ? <CartPage cart={cart} refreshCart={refreshCart} /> : <Navigate to="/login" />} />
        <Route path="/crop-doctor" element={auth ? <CropDoctor /> : <Navigate to="/login" />} />
        <Route path="/seller" element={auth?.role === 'seller' ? <SellerPage /> : <Navigate to="/" />} />
      </Routes>
    </Layout>
  )
}
