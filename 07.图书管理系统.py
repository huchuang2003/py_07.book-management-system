from abc import ABC , abstractmethod
import json

# 书籍类
class Book:
    def __init__(self, book_id, title, author, total_num):
        self.book_id = book_id      # 书籍编号
        self.title = title          # 书籍名称
        self.author = author        # 书籍作者
        self.total_num = total_num  # 书籍数量
        self.__available_num = total_num    # 可借数量

    def borrow_book(self): # 借书籍
        if self.__available_num > 0:
            self.__available_num -= 1
            return True
        else:
            return False

    def return_book(self): # 归还书籍
        self.__available_num += 1

    def get_available_num(self): # 获取可借数量
        return self.__available_num  # __：表示私有属性,只可以通过类内的方法访问
# 抽象类:是一种只能被继承,不能被直接实例化的类,作用就是规定子类必须要实现哪些方式,强调子类必须遵守统一的代码规范
# Python中抽象类是通过abc模块来实现的
# 会员类
class Member(ABC):
    def __init__(self, member_id, name, password):
        self.member_id = member_id      # 会员卡号
        self.name = name                # 会员姓名
        self.__password = password        # 会员密码
        self.__borrowed_books = []        # 借阅书籍列表

    def borrow_book(self, book: Book):       # 借阅书籍
        # 判断当前会员借阅的书籍数量是否达到最大限制
        if len(self.__borrowed_books) >= self.get_max_books():
            print("当前会员已借阅了最大数量，无法再借阅")
            return False

        # 判断书籍是否可借
        if book.borrow_book():
            self.__borrowed_books.append(book)
            print(f"{self.name}成功借阅图书{book.title}")
            return True
        else:
            print(f"图书{book.title}已借完")
            return False

    def return_book(self, book: Book):      # 归还书籍
        if book in self.__borrowed_books:   # 判断书籍是否在借阅列表中
            self.__borrowed_books.remove(book)
            book.return_book()
            print(f"{self.name}成功归还图书{book.title}")
        else:
            print(f"{self.name}没有借阅图书{book.title},请仔细核对")

    def get_borrowed_books(self):
        return self.__borrowed_books.copy()

    # 获取最大借阅数量
    @abstractmethod
    def get_max_books(self) -> int:
        pass

class NormalMember(Member):     # 普通会员类
    def get_max_books(self) -> int:
       return 3

class VipMember(Member):        # VIP会员
    def __init__(self, member_id, name, password, vip_level):
        super().__init__(member_id, name, password)
        self.vip_level = vip_level  # 会员等级

    def get_max_books(self) -> int:
        return 6 + self.vip_level



#图书馆管理系统
class LibrarySystem:
    def __init__(self):             # 创建对象时不需要传入任何参数
        self.books = {}             # 书籍列表 --> {"AI001":Book(...), "AI002":Book(...)}
        self.members = {}           # 会员列表 --> {"M001":Member(...), "M002":Member(...)}
        self.current_member: Member|None = None     # 当前登录会员
        self.load_books_data()      # 加载数据书籍
        self.load_members_data()    # 加载数据会员

    def load_books_data(self):
        #加载data/books.json中的数据
        with open("data/books.json", "r", encoding="utf-8") as f:
            books_data = json.load(f)
            for book in books_data:
                self.books[book["编号"]] = Book(book["编号"], book["标题"], book["作者"], book["数量"])
            print("已加载所有书籍")

    def load_members_data(self):
        #加载data/members.json中的数据
        with open("data/members.json", "r", encoding="utf-8") as f:
            members_data = json.load(f)
            for member in members_data:
                if member["卡号"].startswith("N"):
                    self.members[member["卡号"]] = NormalMember(member["卡号"], member["姓名"], member["密码"])
                elif member["卡号"].startswith("V"):
                    self.members[member["卡号"]] = VipMember(member["卡号"], member["姓名"], member["密码"], member["会员等级"])
        print("已加载所有会员")

    def login(self):#登录
        while True:
            print("欢迎来到图书管理系统,请登录")
            member_id = input("请输入会员卡号:")
            password = input("请输入密码:")

            # 判断会员是否存在
            if member_id not in self.members:
                print("会员不存在")
                continue

            # 判断密码是否正确
            member = self.members[member_id]
            if member._Member__password == password:
                self.current_member = member
                print(f"{member.name}登录成功")
                return True
            else:
                print("密码错误")
                continue

    def run(self): #运行
        if self.login():
            while True:#循环展示菜单
                print("\n1.借阅书籍")
                print("2.归还书籍")
                print("3.查询已借阅书籍")
                print("4.登出系统")
                choice = input("请选择:")
                match choice:
                    case "1":
                        self.borrow_book()
                    case "2":
                        self.return_book()
                    case "3":
                        self.show_borrowed_books()
                    case "4":
                        print("已退出系统,bye")
                        break
                    case _:
                        print("无效的选择")

    def borrow_book(self):#之前的borrow是人与书的交互，现在写的borrow是用来处理系统记录的
        #展示当前可借书籍
        for book_id, book in self.books.items():
            print(f"编号:{book.book_id}, 标题:{book.title}, 作者:{book.author}, 总数:{book.total_num}, 可用数量:{book.get_available_num()}")

        #获取用户输入的书籍编号,执行借书操作
        book_id = input("请输入要借阅的书籍编号:")
        if book_id not in self.books:
            print("书籍不存在")
            return
        self.current_member.borrow_book(self.books[book_id])

    def return_book(self):
        #先显示已借书籍
        borrow_books = self.current_member.get_borrowed_books()
        print("已借书籍:")
        for book in borrow_books:
            print(f"编号:{book.book_id}, 标题:{book.title}, 作者:{book.author}")

        #获取用户输入的,执行归还操作
        book_id = input("请输入要归还的图书编号:")
        target_book = None
        for book in borrow_books:
            if book.book_id == book_id:
                target_book = book
                break
        if target_book is None:
            print("您没有借阅此书籍")
            return
        self.current_member.return_book(self.books[book_id])

    def show_borrowed_books(self):
        borrow_books = self.current_member.get_borrowed_books()
        if len(borrow_books) == 0:
            print("您没有借阅任何书籍")
        else:
            print("已借书籍:")
            for book in borrow_books:
                print(f"编号:{book.book_id}, 标题:{book.title}, 作者:{book.author}")




if __name__ == '__main__':
    ls = LibrarySystem()
    ls.run()























