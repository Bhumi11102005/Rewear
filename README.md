# ReWear – Peer-to-Peer Fashion Rental Marketplace

**ReWear** is a full-stack web application that connects people who want to rent outfits with people who want to earn money by renting out clothes they own.

The platform encourages affordable fashion and sustainable clothing reuse by making outfits available for rent instead of requiring users to purchase them.

## 🌐 Live Website

[Visit ReWear](https://rewear-w99d.onrender.com)

## 💡 Problem Statement

People often purchase expensive outfits for weddings, festivals and special occasions, but wear them only a few times. Meanwhile, many unused outfits remain in people's wardrobes.

ReWear provides a platform where users can list their outfits for rent and other users can discover and book them.

## ✨ Features

- **User Authentication:** User registration, login and logout.
- **List an Outfit:** Users can add outfits with names, categories, descriptions and rental prices.
- **Image Upload:** Upload outfit photographs.
- **Manage Listings:** View, edit and delete personal listings.
- **Browse Outfits:** Explore available outfits.
- **Search and Filtering:** Search outfits and filter by category.
- **Booking System:** Renters can submit booking requests with rental dates.
- **Booking Management:** Owners can approve or reject booking requests.
- **Booking History:** Users can view their booking requests and statuses.
- **Date Conflict Checking:** Prevents conflicting booking requests.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| SQLite | Database management |
| HTML5 | Webpage structure |
| CSS3 | Styling and layouts |
| JavaScript | Frontend interactions |
| Git | Version control |
| GitHub | Source code hosting |
| Render | Website deployment |

## 🏗️ Project Architecture

ReWear follows a simple full-stack architecture:

1. **Frontend:** HTML, CSS and JavaScript provide the user interface.
2. **Backend:** Python and Flask handle application logic and HTTP requests.
3. **Database:** SQLite stores user accounts, outfit listings and booking records.

## 📁 Project Structure

```text
REWEAR/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── instance/
│   └── rewear.db
│
├── static/
│   ├── images/
│   ├── uploads/
│   └── style.css
│
└── templates/
    ├── index.html
    ├── login.html
    ├── register.html
    ├── add_outfit.html
    ├── edit_outfit.html
    ├── my_listings.html
    ├── book_outfit.html
    ├── my_bookings.html
    └── booking_requests.html
```

## ⚙️ Installation and Setup

Follow these steps to run ReWear locally.

### 1. Clone the repository

```bash
git clone https://github.com/Bhumi11102005/Rewear.git
```

### 2. Navigate to the project folder

```bash
cd Rewear
```

### 3. Create a virtual environment

```bash
python3 -m venv .venv
```

### 4. Activate the virtual environment

For macOS/Linux:

```bash
source .venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open the website

Visit:

```text
http://127.0.0.1:5000/
```

## 🗄️ Database

ReWear uses SQLite for data storage.

The application maintains three main tables:

- **Users:** Stores registered user information.
- **Outfits:** Stores outfit details and owner information.
- **Bookings:** Stores rental dates, booking information and request status.

## 🚀 Deployment

The application is deployed using Render and its source code is hosted on GitHub.

Live URL: https://rewear-w99d.onrender.com

**Note:** The free hosting environment may sleep after inactivity and does not guarantee persistent storage for SQLite data or uploaded files.

## 🔮 Future Enhancements

- Secure online payment integration.
- User reviews and ratings.
- Dedicated user dashboard.
- Admin management panel.
- Improved outfit availability management.
- Persistent cloud database and image storage.

## 👩‍💻 Author

**Bhumika Nandwani**

B.Tech Student | Full-Stack Development Project

---

*ReWear – Wear More, Buy Less.*