# Library Management and Automation System

Masaüstü kütüphane yönetim ve otomasyon sistemi. Python (Tkinter) arayüzü ve Microsoft SQL Server veritabanı kullanılarak geliştirilmiştir. Proje, kütüphane personeli ve üyeler için ayrı rollerle çalışan tam kapsamlı bir yönetim sistemidir.

## Özellikler

**Admin Paneli**
- Genel bakış / istatistikler (`overview.py`)
- Yeni personel ekleme ve personel aktivasyonu (`addnewstaff.py`, `staffactivation.py`)
- Üye sınıflandırma ve üyelik politikaları (`memberclassification.py`, `membership.py`)
- Ceza / gecikme ücreti yönetimi (`fines.py`)

**Üye (Member) Paneli**
- Kayıt ol / giriş yap / şifremi unuttum (`signup.py`, `login.py`, `forgot_password.py`)
- Kitap arama (`search_book.py`)
- Kitap rezervasyonu (`reservation.py`)
- Ödünç alma geçmişi (`loans.py`)
- Ödeme / ceza takibi (`payment.py`)
- Profil düzenleme (`edit_profile.py`)
- Hasar bildirimi (`damagereport.py`)

**Personel (Staff) Paneli**
- Personel üzerinden ödünç verme/iade işlemleri (`staff_loan.py`, `staffloanreturn.py`)
- Rezervasyon yönetimi (`reservationmanagement.py`)
- Yeni kitap kaydı (`newbookregistration.py`)

## Kullanılan Teknolojiler
- Dil: Python
- Arayüz:Tkinter
- Veritabanı: Microsoft SQL Server (`pyodbc` ile bağlantı)
- Tasarım:ER diyagramı ile modellenmiş ilişkisel veritabanı şeması

## Veritabanı
Veritabanı bağlantısı `Library/database.py` içinde `pyodbc` ile kurulmaktadır. Projeyi çalıştırmadan önce kendi SQL Server bağlantı bilgilerinizi (`SERVER`, `DATABASE`) bu dosyada güncellemeniz gerekir.

ER diyagramı: `Er_Chendiagram.drawio.png`
Detaylı proje raporu: `Library_Automation_System_Report.pdf`

## Kurulum
bash
pip install pyodbc
python Library/main.py    # Üye/Personel arayüzü için
python admin/main.py      # Admin paneli için


## Proje Yapısı

├── Library/       # Üye ve personel arayüzleri
├── admin/         # Admin paneli
├── Er_Chendiagram.drawio.png
└── Library_Automation_System_Report.pdf


---
Bu proje, Fatih Sultan Mehmet Vakıf Üniversitesi Yazılım Mühendisliği bölümü kapsamında geliştirilmiştir.
