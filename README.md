# Flask Görev Yöneticisi API

Flask ile geliştirilmiş, JWT tabanlı kimlik doğrulama ve kullanıcıya özel görev yönetimi sunan RESTful API.

## 📋 İçindekiler

- [Özellikler](#özellikler)
- [Teknolojiler](#teknolojiler)
- [Kurulum](#kurulum)
- [Ortam Değişkenleri](#ortam-değişkenleri)
- [Veritabanı Modelleri](#veritabanı-modelleri)
- [API Endpoints](#api-endpoints)
- [Kullanım Örnekleri](#kullanım-örnekleri)

## ✨ Özellikler

- 🔐 JWT tabanlı kimlik doğrulama
- 👤 Kullanıcı kayıt ve giriş sistemi
- ✅ Görev oluşturma, okuma, güncelleme ve silme (CRUD)
- 🏷️ Kategori bazlı görev filtreleme
- 📊 Tamamlanma durumuna göre filtreleme
- 🔒 Kullanıcıya özel görev yönetimi
- 🌐 CORS desteği

## 🛠️ Teknolojiler

- **Flask** - Web framework
- **Flask-SQLAlchemy** - ORM
- **Flask-JWT-Extended** - JWT kimlik doğrulama
- **Flask-CORS** - Cross-Origin Resource Sharing
- **Werkzeug** - Şifre hashleme
- **Python-dotenv** - Ortam değişkenleri yönetimi

## 🚀 Kurulum

### Gereksinimler

- Python 3.7+
- pip

### Adımlar

1. **Depoyu klonlayın**
```bash
git clone https://github.com/Hasmolam/Flask-Task-Manager-API.git
cd Flask-Task-Manager-API
```

2. **Sanal ortam oluşturun ve aktifleştirin**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows
```

3. **Bağımlılıkları yükleyin**
```bash
pip install -r requirements.txt
```

4. **Ortam değişkenlerini yapılandırın**
```bash
cp .env.example .env
```
`.env` dosyasını düzenleyin ve gerekli değerleri girin.

5. **Veritabanını oluşturun**
```python
python
>>> from app import app, db
>>> with app.app_context():
...     db.create_all()
>>> exit()
```

6. **Uygulamayı çalıştırın**
```bash
python app.py
```

Uygulama varsayılan olarak `http://127.0.0.1:5000` adresinde çalışacaktır.

## 🔧 Ortam Değişkenleri

`.env` dosyasında aşağıdaki değişkenleri ayarlayın:

```env
JWT_SECRET_KEY=your_super_secret_key_here
SQLALCHEMY_DATABASE_URI=sqlite:///database.db
```

### Açıklamalar:

- `JWT_SECRET_KEY`: JWT token'larını imzalamak için kullanılan gizli anahtar
- `SQLALCHEMY_DATABASE_URI`: Veritabanı bağlantı URI'si (SQLite, PostgreSQL, MySQL vb.)

## 📊 Veritabanı Modelleri

### User (Kullanıcı)
```python
- id: Integer (Primary Key)
- username: String(80) (Unique, Not Null)
- password_hashed: String(128) (Not Null)
```

### Task (Görev)
```python
- id: Integer (Primary Key)
- title: String(100) (Not Null)
- content: String(200) (Not Null)
- category: String(50)
- completion: Boolean (Default: False)
- user_id: Integer (Foreign Key -> User.id)
```

## 🌐 API Endpoints

### Kimlik Doğrulama

#### Kayıt Ol
```http
POST /register
Content-Type: application/json

{
  "username": "kullaniciadi",
  "password": "sifre123"
}
```

**Başarılı Yanıt:** `201 Created`
```json
{
  "message": "Kullanıcı başarıyla oluşturuldu!"
}
```

#### Giriş Yap
```http
POST /login
Content-Type: application/json

{
  "username": "kullaniciadi",
  "password": "sifre123"
}
```

**Başarılı Yanıt:** `200 OK`
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Görev İşlemleri

**Not:** Tüm görev işlemleri için Bearer Token gereklidir:
```
Authorization: Bearer <access_token>
```

#### Görev Oluştur
```http
POST /tasks
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Alışveriş Yap",
  "content": "Market alışverişi listesi hazırla",
  "category": "Kişisel"
}
```

**Başarılı Yanıt:** `201 Created`
```json
{
  "message": "Görev başarıyla oluşturuldu",
  "post": {
    "id": 1,
    "title": "Alışveriş Yap",
    "content": "Market alışverişi listesi hazırla",
    "category": "Kişisel",
    "completion": false,
    "user_id": 1
  }
}
```

#### Tüm Görevleri Listele
```http
GET /tasks
Authorization: Bearer <token>
```

**Query Parametreleri (Opsiyonel):**
- `category`: Kategoriye göre filtrele (örn: `?category=Kişisel`)
- `status`: Duruma göre filtrele (`completed` veya `pending`)

**Başarılı Yanıt:** `200 OK`
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Alışveriş Yap",
      "content": "Market alışverişi listesi hazırla",
      "category": "Kişisel",
      "completion": false
    }
  ]
}
```

#### Tek Görev Getir
```http
GET /tasks/<task_id>
Authorization: Bearer <token>
```

**Başarılı Yanıt:** `200 OK`
```json
{
  "id": 1,
  "title": "Alışveriş Yap",
  "content": "Market alışverişi listesi hazırla",
  "category": "Kişisel",
  "completion": false
}
```

#### Görev Güncelle
```http
PUT /tasks/<task_id>
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Alışveriş Yap - Güncellendi",
  "content": "Market alışverişi yapıldı",
  "category": "Kişisel",
  "completion": true
}
```

**Başarılı Yanıt:** `200 OK`
```json
{
  "message": "Görev başarıyla güncellendi!"
}
```

#### Görev Sil
```http
DELETE /tasks/<task_id>
Authorization: Bearer <token>
```

**Başarılı Yanıt:** `200 OK`
```json
{
  "message": "Görev başarıyla silindi!"
}
```

## 💡 Kullanım Örnekleri

### cURL ile Örnek Kullanım

1. **Kullanıcı Kaydı:**
```bash
curl -X POST http://127.0.0.1:5000/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"test123"}'
```

2. **Giriş Yapma:**
```bash
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"test123"}'
```

3. **Görev Oluşturma:**
```bash
curl -X POST http://127.0.0.1:5000/tasks \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{"title":"Yeni Görev","content":"Görev açıklaması","category":"İş"}'
```

4. **Görevleri Listeleme (Filtreyle):**
```bash
# Kategoriye göre
curl -X GET "http://127.0.0.1:5000/tasks?category=İş" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"

# Duruma göre
curl -X GET "http://127.0.0.1:5000/tasks?status=pending" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 🔒 Güvenlik Notları

- Şifreler `pbkdf2:sha256` algoritması ile hashlenir
- JWT token'ları ile güvenli kimlik doğrulama
- Kullanıcılar sadece kendi görevlerine erişebilir
- Yetkisiz erişim denemeleri `403 Forbidden` ile reddedilir

## 🐛 Hata Kodları

- `400 Bad Request` - Eksik veya geçersiz veri
- `401 Unauthorized` - Kimlik doğrulama hatası
- `403 Forbidden` - Yetkisiz erişim
- `404 Not Found` - Kaynak bulunamadı
- `409 Conflict` - Kullanıcı adı zaten mevcut

## 📝 Lisans

Bu proje açık kaynaklıdır ve özgürce kullanılabilir.

## 🤝 Katkıda Bulunma

Katkılarınızı bekliyoruz! Lütfen pull request göndermekten çekinmeyin.

---

**Geliştirici:** Hasan Hüseyin Yolcu  
**Tarih:** 2025