# Система продажи цифровых книг
import json
import xml.etree.ElementTree as ET


# Классы исключений
class BookDataError(Exception):
    """Пользовательское исключение для ошибок данных книги"""
    pass


class UserDataError(Exception):
    """Пользовательское исключение для ошибок данных пользователя"""
    pass


class PaymentError(Exception):
    """Базовое исключение для ошибок оплаты"""
    pass


class InsufficientFundsError(PaymentError):
    """Конкретное исключение - недостаточно средств на счете"""
    # Наследуем от PaymentError
    pass


# Основные классы предметной области
class Book:
    _instances = {}

    # Конструктор класса с валидацией данных
    def __init__(self, book_id: int, title: str, author: str, price: float, genre: str):
        if not isinstance(book_id, int) or book_id <= 0:
            raise BookDataError("ID книги должен быть целым положительным числом")
        if not title or not isinstance(title, str):
            raise BookDataError("Название книги не может быть пустым")
        if not author or not isinstance(author, str):
            raise BookDataError("Автор не может быть пустым")
        if not isinstance(price, (int, float)) or price <= 0:
            raise BookDataError("Цена должна быть положительным числом")
        if not genre or not isinstance(genre, str):
            raise BookDataError("Жанр не может быть пустым")

        # Инициализация атрибутов экземпляра
        self.book_id = book_id
        self.title = title
        self.author = author
        self.price = price
        self.genre = genre

    @classmethod
    # Метод для создания книги с проверкой ID
    def create(cls, book_id: int, title: str, author: str, price: float, genre: str):
        if book_id in cls._instances:
            raise BookDataError(f"Книга с ID {book_id} уже существует")
        book = cls(book_id, title, author, price, genre)  # Создаем экземпляр
        cls._instances[book_id] = book  # Сохраняем его
        return book

    @classmethod
    def get_all(cls):  # Метод для получения всех книг
        return list(cls._instances.values())

    @classmethod
    def clear_all(cls):  # Метод для очистки всех книг
        cls._instances.clear()

    def __str__(self):  # Метод для очистки всех книг
        return f"📖 '{self.title}' - {self.author} | {self.genre} | {self.price} руб. "


class User:
    _instances = {}

    # Конструктор класса с валидацией
    def __init__(self, user_id: int, username: str, email: str, balance: float = 0):
        if not isinstance(user_id, int) or user_id <= 0:
            raise UserDataError("ID пользователя должен быть положительным целым числом")
        if not username or not isinstance(username, str):
            raise UserDataError("Имя пользователя не может быть пустым")
        if not email or not isinstance(email, str):
            raise UserDataError("Email не может быть пустым")
        if not isinstance(balance, (int, float)) or balance < 0:
            raise UserDataError("Баланс не может быть отрицательным")

        # Инициализация атрибутов
        self.user_id = user_id
        self.username = username
        self.email = email
        self.balance = balance
        self.purchased_books = []

    @classmethod  # Создание пользователя с проверкой ID
    def create(cls, user_id: int, username: str, email: str, balance: float = 0.0):
        if user_id in cls._instances:
            raise UserDataError(f'Пользователь с ID {user_id} уже существует')

        user = cls(user_id, username, email, balance)
        cls._instances[user_id] = user
        return user

    @classmethod
    def get_all(cls):
        return list(cls._instances.values())

    @classmethod
    def clear_all(cls):
        cls._instances.clear()

    def __str__(self):
        return f"👤 {self.username} | ✉️ {self.email} | Баланс: {self.balance} руб."


class ShoppingCart:
    def __init__(self, user: User):
        self.user = user
        self.items = []

    def add_book(self, book: Book, quantity: int = 1):
        if not isinstance(book, Book):
            raise TypeError("Можно добавить только объекты Book")
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Количество должно быть целым положительным числом")

        self.items.append({"book": book, "quantity": quantity})

    def get_total(self):
        return sum(item["book"].price * item["quantity"] for item in self.items)

    def is_empty(self):
        return len(self.items) == 0

    def __str__(self):
        if self.is_empty():
            return "Корзина пуста"

        result = f"🛒 Корзина {self.user.username}:\n"
        for item in self.items:
            book = item["book"]
            quantity = item["quantity"]
            result += f"    {book.title} - {book.price} * {quantity} = {book.price * quantity} руб.\n"
        result += f"    💰Итого: {self.get_total()} руб."
        return result


class Purchase:
    _instances = {}

    def __init__(self, purchase_id: int, user: User, cart: ShoppingCart):
        if not isinstance(purchase_id, int) or purchase_id <= 0:
            raise ValueError("ID покупки должен быть положительным числом")
        if not isinstance(user, User):
            raise TypeError("user должен быть объектом User")
        if not isinstance(cart, ShoppingCart) or cart.is_empty():
            raise ValueError("Корзина не может быть пустой")

        self.purchase_id = purchase_id
        self.user = user
        self.items = cart.items
        self.total_amount = cart.get_total()

    @classmethod
    def create(cls, purchase_id: int, user: User, cart: ShoppingCart):
        purchase = cls(purchase_id, user, cart)
        cls._instances[purchase_id] = purchase
        return purchase

    @classmethod
    def get_all(cls):
        return list(cls._instances.values())

    @classmethod
    def clear_all(cls):
        cls._instances.clear()

    def __str__(self):
        result = f"🧾 Чек {self.purchase_id}:\n"
        result += f"     Покупатель: {self.user.username}\n"
        for item in self.items:
            book = item["book"]
            quantity = item["quantity"]
            result += f"    {book.title} - {book.price} руб. * {quantity} шт.\n"
        result += f"   Итого: {self.total_amount} руб."
        return result


class Review:
    _instances = {}

    def __init__(self, review_id: int, user: User, book: Book, rating: int, comment: str):
        if not isinstance(review_id, int) or review_id <= 0:
            raise ValueError("ID отзыва должен быть положительным числом")
        if not isinstance(user, User):
            raise TypeError("user должен быть объектом User")
        if not isinstance(book, Book):
            raise TypeError("book должен быть объектом Book")
        if not isinstance(rating, int) or not (1 <= rating <= 5):
            raise ValueError("Рейтинг должен быть целым числом от 1 до 5")
        if not isinstance(comment, str):
            raise TypeError("Комментарий должен быть строкой")

        self.review_id = review_id
        self.user = user
        self.book = book
        self.rating = rating
        self.comment = comment

    @classmethod
    def create(cls, review_id: int, user: User, book: Book, rating: int, comment: str):
        review = cls(review_id, user, book, rating, comment)
        cls._instances[review_id] = review
        return review

    @classmethod
    def get_all(cls):
        return list(cls._instances.values())

    @classmethod
    def clear_all(cls):
        cls._instances.clear()

    def __str__(self):
        stars = "❤️" * self.rating + "🤍" * (5 - self.rating)
        return f"{stars} Отзыв от {self.user.username} на '{self.book.title}': {self.comment}"


class PaymentSystem:
    @staticmethod
    def process_payment(user: User, amount: float):
        if not isinstance(user, User):
            raise TypeError("user должен быть объектом User")
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValueError("Сумма должна быть положительным числом")
        if user.balance < amount:
            raise InsufficientFundsError(
                f"Недостаточно средств.\nНеобходимо: {amount} руб., баланс: {user.balance} руб.")

        user.balance -= amount
        return True

    @staticmethod
    def add_founds(user: User, amount: float):
        if not isinstance(user, User):
            raise TypeError("user должен быть объектом User")
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise PaymentError("Сумма пополнения должна быть положительной")

        user.balance += amount


class DataManager:
    @staticmethod
    def save_to_json(filename: str):
        try:
            data = {
                "books": [
                    {
                        "book_id": book.book_id,
                        "title": book.title,
                        "author": book.author,
                        "price": book.price,
                        "genre": book.genre
                    } for book in Book.get_all()
                ],
                "users": [
                    {
                        "user_id": user.user_id,
                        "username": user.username,
                        "email": user.email,
                        "balance": user.balance,
                        "purchased_books": [book.book_id for book in user.purchased_books]
                    } for user in User.get_all()
                ],
                "purchases": [
                    {
                        "purchase_id": purchase.purchase_id,
                        "user_id": purchase.user.user_id,
                        "items": [
                            {
                                "book_id": item["book"].book_id,
                                "quantity": item["quantity"]
                            } for item in purchase.items
                        ],
                        "total_amount": purchase.total_amount
                    } for purchase in Purchase.get_all()
                ],
                "reviews": [
                    {
                        "review_id": review.review_id,
                        "user_id": review.user.user_id,
                        "book_id": review.book.book_id,
                        "rating": review.rating,
                        "comment": review.comment
                    } for review in Review.get_all()
                ]
            }

            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            print(f"✔️ Данные успешно сохранены в {filename}")

        except Exception as e:
            print(f"✖️ Ошибка при сохранении в JSON: {e}")
            raise

    @staticmethod
    def load_from_json(filename: str):
        try:
            Book.clear_all()
            User.clear_all()
            Purchase.clear_all()
            Review.clear_all()

            with open(filename, 'r', encoding="utf-8") as f:
                data = json.load(f)

            book_map = {}
            for book_data in data.get("books", []):
                book = Book.create(
                    book_id=book_data["book_id"],
                    title=book_data["title"],
                    author=book_data["author"],
                    price=book_data["price"],
                    genre=book_data["genre"],
                )
                book_map[book.book_id] = book

            user_map = {}
            for user_data in data.get("users", []):
                user = User.create(
                    user_id=user_data["user_id"],
                    username=user_data["username"],
                    email=user_data["email"],
                    balance=user_data["balance"],
                )
                user_map[user.user_id] = user

                for book_id in user_data.get("purchases", []):
                    if book_id in book_map:
                        user.purchased_books.append(book_map[book_id])

            for purchase_data in data.get("purchases", []):
                user = user_map.get(purchase_data["user_id"])
                if user:
                    cart = ShoppingCart(user)
                    for item_data in purchase_data["items"]:
                        book = book_map.get(item_data["book_id"])
                        if book:
                            cart.add_book(book, item_data["quantity"])
                    Purchase.create(purchase_data["purchase_id"], user, cart)

            for review_data in data.get("reviews", []):
                user = user_map.get(review_data["user_id"])
                book = book_map.get(review_data["book_id"])
                if user and book:
                    Review.create(
                        review_id=review_data["review_id"],
                        user=user,
                        book=book,
                        rating=review_data["rating"],
                        comment=review_data["comment"]
                    )
            print(f"✔️ Данные из {filename} успешно загружены")
        except FileNotFoundError:
            print(f"⚠️ Файл {filename} не найден")
        except json.JSONDecodeError:
            print(f"✖️ Ошибка чтения JSON файла {filename}")
        except Exception as e:
            print(f"✖️ Критическая ошибка при загрузке: {e}")

    @staticmethod
    def save_to_xml(filename: str):
        try:
            root = ET.Element("digital_bookstore")

            books_elem = ET.SubElement(root, "books")
            for book in Book.get_all():
                book_elem = ET.SubElement(books_elem, "book")
                ET.SubElement(book_elem, "id").text = str(book.book_id)
                ET.SubElement(book_elem, "title").text = book.title
                ET.SubElement(book_elem, "author").text = book.author
                ET.SubElement(book_elem, "price").text = str(book.price)
                ET.SubElement(book_elem, "genre").text = book.genre

            users_elem = ET.SubElement(root, "users")
            for user in User.get_all():
                user_elem = ET.SubElement(users_elem, "user")
                ET.SubElement(user_elem, "id").text = str(user.user_id)
                ET.SubElement(user_elem, "username").text = user.username
                ET.SubElement(user_elem, "email").text = user.email
                ET.SubElement(user_elem, "balance").text = str(user.balance)

                purchase_elem = ET.SubElement(user_elem, "purchased_books")
                for book in user.purchased_books:
                    ET.SubElement(purchase_elem, "book_id").text = str(book.book_id)

            purchases_elem = ET.SubElement(root, "purchases")
            for purchase in Purchase.get_all():
                purchase_elem = ET.SubElement(purchases_elem, "purchase")
                ET.SubElement(purchase_elem, "id").text = str(purchase.purchase_id)
                ET.SubElement(purchase_elem, "user_id").text = str(purchase.user.user_id)
                ET.SubElement(purchase_elem, "total_amount").text = str(purchase.total_amount)

                items_elem = ET.SubElement(purchase_elem, "items")
                for item in purchase.items:
                    item_elem = ET.SubElement(items_elem, "item")
                    ET.SubElement(item_elem, "book_id").text = str(item["book"].book_id)
                    ET.SubElement(item_elem, "quantity").text = str(item["quantity"])

            reviews_elem = ET.SubElement(root, "reviews")
            for review in Review.get_all():
                review_elem = ET.SubElement(reviews_elem, "review")
                ET.SubElement(review_elem, "id").text = str(review.review_id)
                ET.SubElement(review_elem, "user_id").text = str(review.user.user_id)
                ET.SubElement(review_elem, "book_id").text = str(review.book.book_id)
                ET.SubElement(review_elem, "rating").text = str(review.rating)
                ET.SubElement(review_elem, "comment").text = review.comment

            tree = ET.ElementTree(root)
            tree.write(filename, encoding="utf-8", xml_declaration=True)
            print(f"✔️ Данные усаешно сохранены в {filename}")
        except Exception as e:
            print(f"✖️ Ошибка при сохранении в XML: {e}")
            raise


class BookStoreSistem:
    def __init__(self):
        self.clear_data()

    def clear_data(self):
        Book.clear_all()
        User.clear_all()
        Purchase.clear_all()
        Review.clear_all()
        print("✔️ Все данные очищены")

    def show_menu(self):
        print("\n" + "=" * 50)
        print("📚 ЦИФРОВОЙ КНИЖНЫЙ МАГАЗИН")
        print("=" * 50)
        print("1. Добавить книгу")
        print("2. Зарегистрировать пользователя")
        print("3. Показать каталог книг")
        print("4. Пополнить баланс")
        print("5. Купить книгу")
        print("6. Оставить отзыв")
        print("7. Показать отзывы")
        print("8. Показать историю покупок")
        print("9. Сохранить данные (JSON)")
        print("10. Сохранить данные (XML)")
        print("11. Загрузить данные")
        print("12. Очистить все данные")
        print("0. Выход")
        print("=" * 50)

    def add_book_interactive(self):
        print("\n--- Добавление книги ---")
        try:
            book_id = int(input("Введите ID книги: "))
            title = input("Введите название: ")
            author = input("Введите автора: ")
            price = float(input("Введите цену: "))
            genre = input("Введите жанр: ")

            Book.create(book_id, title, author, price, genre)
            print("✔️ Книга добавлена в магазин")

        except Exception as e:
            print(f"✖️ Ошибка: {e}")

    def add_user_interactive(self):
        print("\n--- Регистрация пользователя ---")
        try:
            user_id = int(input("Введите ID пользователя: "))
            username = input("Введите имя пользователя: ")
            email = input("Введите email: ")
            balance_input = input("Введите начальный баланс (по умолчанию 0): ") or "0"
            balance = float(balance_input)

            User.create(user_id, username, email, balance)
            print("✔️ Пользователь зарегистрирован")

        except Exception as e:
            print(f"✖️ Ошибка: {e}")

    def show_catalog(self):
        print("\n--- Каталог книг ---")
        books = Book.get_all()
        if not books:
            print("📭 В магазине пока нет книг")
            return

        for i, book in enumerate(books, 1):
            print(f"{i}. {book}")

    def add_funds_interactive(self):
        print("\n--- Пополнение баланса ---")
        try:
            users = User.get_all()
            if not users:
                print("✖️ Нет зарегистрированных пользователей")
                return

            print("Пользователи:")
            for user in users:
                print(f"  ID: {user.user_id}, {user.username}, Баланс: {user.balance} руб.")

            user_id = int(input("Введите ID пользователя: "))
            user = next((u for u in users if u.user_id == user_id), None)
            if not user:
                print("✖️ Пользователь не найден")
                return

            amount = float(input("Введите сумму пополнения: "))
            PaymentSystem.add_founds(user, amount)
            print("✔️ Баланс успешно пополнен")

        except Exception as e:
            print(f"✖️ Ошибка: {e}")

    def purchase_book_interactive(self):
        print("\n--- Покупка книги ---")
        try:
            users = User.get_all()
            if not users:
                print("✖️ Нет зарегистрированных пользователей")
                return

            print("Пользователи:")
            for user in users:
                print(f"  ID: {user.user_id}, {user.username}, Баланс: {user.balance} руб.")

            user_id = int(input("Введите ID пользователя: "))
            user = next((u for u in users if u.user_id == user_id), None)
            if not user:
                print("✖️ Пользователь не найден")
                return

            books = Book.get_all()
            if not books:
                print("✖️ В магазине нет книг")
                return

            print("Доступные книги:")
            for book in books:
                print(f"  ID: {book.book_id}, {book.title} - {book.price} руб.")

            book_id = int(input("Введите ID книги: "))
            book = next((b for b in books if b.book_id == book_id), None)
            if not book:
                print("✖️ Книга не найдена")
                return

            # Обрабатываем покупку
            if PaymentSystem.process_payment(user, book.price):
                user.purchased_books.append(book)
                cart = ShoppingCart(user)
                cart.add_book(book)
                purchase_id = len(Purchase.get_all()) + 1
                Purchase.create(purchase_id, user, cart)
                print("✔️ Книга успешно куплена!")
                print(f"💾 Книга добавлена в вашу библиотеку")

        except Exception as e:
            print(f"✖️ Ошибка: {e}")

    def add_review_interactive(self):
        print("\n--- Добавление отзыва ---")
        try:
            users = User.get_all()
            if not users:
                print("✖️ Нет пользователей")
                return

            print("Пользователи:")
            for user in users:
                print(f"  ID: {user.user_id}, {user.username}")

            user_id = int(input("Введите ID пользователя: "))
            user = next((u for u in users if u.user_id == user_id), None)
            if not user:
                print("✖️ Пользователь не найден")
                return

            books = Book.get_all()
            if not books:
                print("✖️ Нет книг")
                return

            print("Книги:")
            for book in books:
                print(f"  ID: {book.book_id}, {book.title}")

            book_id = int(input("Введите ID книги: "))
            book = next((b for b in books if b.book_id == book_id), None)
            if not book:
                print("✖️ Книга не найдена")
                return

            review_id = len(Review.get_all()) + 1
            rating = int(input("Рейтинг (1-5): "))
            comment = input("Комментарий: ")

            Review.create(review_id, user, book, rating, comment)
            print("✔️ Отзыв успешно добавлен!")

        except Exception as e:
            print(f"✖️ Ошибка: {e}")

    def show_reviews(self):
        print("\n--- Отзывы ---")
        reviews = Review.get_all()
        if not reviews:
            print("📭 Отзывов пока нет")
            return

        for review in reviews:
            print(f"  {review}")

    def show_purchase_history(self):
        print("\n--- История покупок ---")
        purchases = Purchase.get_all()
        if not purchases:
            print("📭 Покупок пока нет")
            return

        for purchase in purchases:
            print(purchase)

    def run(self):
        print("👋 Добро пожаловать в цифровой книжный магазин!")

        while True:
            self.show_menu()
            choice = input("Введите число, обозначающее действие: ")
            try:
                if choice == "1":
                    self.add_book_interactive()
                elif choice == "2":
                    self.add_user_interactive()
                elif choice == "3":
                    self.show_catalog()
                elif choice == "4":
                    self.add_funds_interactive()
                elif choice == "5":
                    self.purchase_book_interactive()
                elif choice == "6":
                    self.add_review_interactive()
                elif choice == "7":
                    self.show_reviews()
                elif choice == "8":
                    self.show_purchase_history()
                elif choice == "9":
                    DataManager.save_to_json("bookstore.json")
                elif choice == "10":
                    DataManager.save_to_xml("bookstore.xml")
                elif choice == "11":
                    DataManager.load_from_json("bookstore.json")
                elif choice == "12":
                    self.clear.data
                elif choice == "0":
                    print("👋 До свидания! Спасибо за посещение. Будем ждать вас снова!")
                else:
                    print("✖️ Не вышло. Попробуйте снова!")
            except Exception as e:
                print(f"🛡️ Программа обработала ошибку: {e}")
            input("\nНажмите Enter, чтобы продолжить...")


# ИНТЕРАКТИВНАЯ СИСТЕМА
def demonstrate_system():
    print("ДЕМОНСТРАЦИЯ РАБОТЫ")
    print("=" * 50)

    Book.clear_all()
    User.clear_all()
    Purchase.clear_all()
    Review.clear_all()

    try:
        print("\n1. Создание книг и пользователей:")
        book1 = Book.create(1, "Captain`s Daughter", "Pushkin A.S.", 558.99, "Fiction")
        book2 = Book.create(2, "Rich dad, Poor dad", "Dude", 1299.0, "Fantastic")
        user1 = User.create(1, "OllTauu", "vanya.pru@mail.ru", 100000.0)
        print("     ✔️ Созданы 2 книги и 1 пользователь!")

        print("\n2. Операции с балансом")
        PaymentSystem.add_founds(user1, 500)
        print("     ✔️ Баланс пополнен на 500 руб.!")

        print("\n3. Покупка книги")
        cart = ShoppingCart(user1)
        cart.add_book(book1, quantity=1)
        PaymentSystem.process_payment(user1, book1.price)
        Purchase.create(1, user1, cart)
        user1.purchased_books.append(book1)
        print("     ✔️ Книга куплена! Чек создан.")

        print("\n4. Добавление отзыва")
        review = Review.create(1, user1, book1, 5, "Настоящая классика! Пушкину респект")
        print("     ✔️ Отзыв добавлен!")

        print("\n5. Сериализация данных")
        DataManager.save_to_json("demo.json")
        DataManager.save_to_xml("demo.xml")
        print("     ✔️ Данные сохранены в JSON и XML форматах")

        print("\n6. Демонстрация обработки ошибок")
        # Повторяющийся ID
        try:
            Book.create(1, "Duplicate Book", "Author", 100.0, "Genre")
        except BookDataError as e:
            print(f"    ✔️ Обработано исключение BookDataError: {e}")

        # Недостаточно средств
        try:
            PaymentSystem.process_payment(user1, 99999999)
        except InsufficientFundsError as e:
            print(f"    ✔️ Обработано исключение InsufficientFundsError: {e}")

        # Неверный рейтинг
        try:
            Review.create(2, user1, book2, 6, "Недавно новую цифру выучил, так круто")
        except ValueError as e:
            print(f"    ✔️ Обработано исключение ValueError: {e}")

        print("\n" + "=" * 50)
        print("✔️ ДЕМОНСТРАЦИЯ УСПЕШНО ЗАВЕРШЕНА! СПАСИБО ЗА ВНИМАНИЕ")
        print("=" * 50)
        return True
    except Exception as e:
        print(f"    ✖️ Ошибка в демонстрации: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("ЛАБОРАТОРНАЯ РАБОТА: СИСТЕМА ПРОДАЖИ ЦИФРОВЫХ КНИГ")
    print("=" * 50)

    demonstrate_system()

    input("\n Нажмите Enter для перехода в интерактивный режим...")

    system = BookStoreSistem()
    system.run()


if __name__ == "__main__":
    main()
