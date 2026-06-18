from abc import ABC, abstractmethod

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name, balance=0):
        self.account_number = account_number
        self.owner_name = owner_name
        self.__balance = balance

    @property
    def owner_name(self):
        return self._owner_name

    @owner_name.setter
    def owner_name(self, value):
        self._owner_name = " ".join(value.strip().upper().split())

    @property
    def balance(self):
        return self.__balance

    def _increase_balance(self, amount):
        self.__balance += amount

    def _decrease_balance(self, amount):
        self.__balance -= amount

    def _set_balance(self, amount):
        self.__balance = amount

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner_name, balance, interest_rate):
        super().__init__(account_number, owner_name, balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        self._increase_balance(amount)

    def withdraw(self, amount):
        fee = amount * 0.02
        total = amount + fee

        if total > self.balance:
            raise ValueError("Số dư không đủ.")

        self._decrease_balance(total)

        return fee

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._increase_balance(interest)
        return interest

class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner_name, balance, credit_limit):
        super().__init__(account_number, owner_name, balance)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        self._increase_balance(amount)

    def withdraw(self, amount):
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép")

        self._decrease_balance(amount)


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5_000_000:
            cashback = amount * 0.01
            self._increase_balance(cashback)
            return cashback
        return 0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    pass


class VNPayGateway:
    def execute_pay(self, account, amount):
        print(
            f"[Hệ thống VNPay]: Đang kết nối tới tài khoản "
            f"{account.account_number}..."
        )
        account.withdraw(amount)


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(
            f"[Hệ thống Viettel Money]: Đang kết nối tới tài khoản "
            f"{account.account_number}..."
        )
        account.withdraw(amount)


def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)

        print("Xác thực thanh toán bằng Duck Typing thành công!")
        print(
            f"Tài khoản đã thanh toán hóa đơn giá trị: "
            f"{amount:,.0f} VND."
        )
        print(
            f"Số dư mới: "
            f"{account.balance:,.0f} VND."
        )

    except AttributeError:
        print(
            "Cổng thanh toán không hợp lệ hoặc chưa được tích hợp"
        )

    except Exception as e:
        print("Lỗi:", e)


accounts = []
current_account = None


def create_account():
    global current_account

    print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
    print("1. Savings Account")
    print("2. Credit Account")
    print("3. Hybrid Account")

    choice = input("Chọn loại tài khoản (1-3): ")

    account_number = input(
        "Nhập số tài khoản 10 chữ số: "
    )

    if not BaseAccount.validate_account_number(account_number):
        print(
            "Số tài khoản không hợp lệ! "
            "Phải gồm đúng 10 chữ số."
        )
        return

    owner_name = input("Nhập tên chủ tài khoản: ")

    try:
        balance = float(
            input("Nhập số dư ban đầu: ")
        )

        if choice == "1":
            rate = float(
                input(
                    "Nhập lãi suất năm (vd 0.05): "
                )
            )

            acc = SavingsAccount(
                account_number,
                owner_name,
                balance,
                rate
            )

        elif choice == "2":
            limit = float(
                input(
                    "Nhập hạn mức tín dụng: "
                )
            )

            acc = CreditAccount(
                account_number,
                owner_name,
                balance,
                limit
            )

        elif choice == "3":
            rate = float(
                input(
                    "Nhập lãi suất năm (vd 0.05): "
                )
            )

            acc = HybridAccount(
                account_number,
                owner_name,
                balance,
                rate
            )

        else:
            print("Loại tài khoản không hợp lệ.")
            return

        accounts.append(acc)
        current_account = acc

        print("\nMở tài khoản thành công!")
        print(
            "Chủ tài khoản:",
            acc.owner_name
        )

    except ValueError:
        print("Dữ liệu không hợp lệ.")


def show_info():
    global current_account

    if current_account is None:
        print(
            "Hệ thống chưa có thông tin tài khoản."
        )
        return

    print("\n--- THÔNG TIN TÀI KHOẢN ---")

    print(
        "Loại tài khoản:",
        current_account.__class__.__name__
    )

    print(
        "Ngân hàng:",
        current_account.bank_name
    )

    print(
        "Số tài khoản:",
        current_account.account_number
    )

    print(
        "Chủ tài khoản:",
        current_account.owner_name
    )

    print(
        f"Số dư: "
        f"{current_account.balance:,.0f} VND"
    )

    if isinstance(
            current_account,
            SavingsAccount):
        print(
            f"Lãi suất: "
            f"{current_account.interest_rate * 100:.2f}%"
        )

    if isinstance(
            current_account,
            CreditAccount):
        print(
            f"Hạn mức tín dụng: "
            f"{current_account.credit_limit:,.0f}"
        )

    print("\nMRO:")

    for cls in current_account.__class__.mro():
        print("-", cls.__name__)


def transaction():
    global current_account

    if current_account is None:
        print("Chưa có tài khoản.")
        return

    print("\n--- GIAO DỊCH ---")
    print("1. Nạp tiền")
    print("2. Rút tiền")

    choice = input(
        "Chọn giao dịch (1-2): "
    )

    try:
        amount = float(
            input("Nhập số tiền: ")
        )

        if amount <= 0:
            raise ValueError

        if choice == "1":

            current_account.deposit(amount)

            cashback = 0

            if isinstance(
                    current_account,
                    DigitalPremiumMixin):
                cashback = current_account.cashback_reward(
                    amount
                )

            print("Nạp tiền thành công!")

            if cashback:
                print(
                    f"[Ưu đãi Premium]: "
                    f"Hoàn tiền "
                    f"{cashback:,.0f} VND"
                )

            print(
                f"Số dư mới: "
                f"{current_account.balance:,.0f} VND"
            )

        elif choice == "2":

            if isinstance(
                    current_account,
                    SavingsAccount):

                fee = current_account.withdraw(
                    amount
                )

                print("Rút tiền thành công!")
                print(
                    f"Phí phạt: "
                    f"{fee:,.0f} VND"
                )

            else:
                current_account.withdraw(
                    amount
                )

                print("Rút tiền thành công!")

            print(
                f"Số dư hiện tại: "
                f"{current_account.balance:,.0f} VND"
            )

    except Exception as e:
        print("Lỗi:", e)


def apply_interest_menu():
    global current_account

    if current_account is None:
        print("Chưa có tài khoản.")
        return

    if not isinstance(
            current_account,
            SavingsAccount):
        print(
            "Tính năng này không hỗ trợ."
        )
        return

    before = current_account.balance

    interest = current_account.apply_interest()

    print("\n--- TÍNH LÃI ---")

    print(
        f"Số dư trước: "
        f"{before:,.0f} VND"
    )

    print(
        f"Tiền lãi: "
        f"{interest:,.0f} VND"
    )

    print(
        f"Số dư mới: "
        f"{current_account.balance:,.0f} VND"
    )


def compare_accounts():
    global current_account

    if current_account is None:
        print("Chưa có tài khoản.")
        return

    if len(accounts) < 2:
        print(
            "Cần ít nhất 2 tài khoản."
        )
        return

    print("\nDanh sách tài khoản:")

    available = []

    for acc in accounts:
        if acc != current_account:
            available.append(acc)

    for i, acc in enumerate(
            available,
            start=1):
        print(
            f"{i}. "
            f"{acc.account_number} - "
            f"{acc.owner_name}"
        )

    try:
        index = int(
            input("Chọn tài khoản: ")
        ) - 1

        other = available[index]

        if current_account < other:
            print(
                "[__lt__] "
                "Tài khoản hiện tại "
                "nhỏ hơn."
            )
        else:
            print(
                "[__lt__] "
                "Tài khoản hiện tại "
                "không nhỏ hơn."
            )

        total = current_account + other

        print(
            f"[__add__] Tổng tiền: "
            f"{total:,.0f} VND"
        )

    except Exception as e:
        print("Lỗi:", e)


def payment_menu():
    global current_account

    if current_account is None:
        print("Chưa có tài khoản.")
        return

    print("\n--- THANH TOÁN ---")
    print("1. VNPay")
    print("2. Viettel Money")

    choice = input(
        "Chọn cổng thanh toán: "
    )

    amount = float(
        input("Nhập số tiền hóa đơn: ")
    )

    if choice == "1":
        gateway = VNPayGateway()

    elif choice == "2":
        gateway = ViettelMoneyGateway()

    else:
        class FakeGateway:
            pass

        gateway = FakeGateway()

    process_payment(
        gateway,
        current_account,
        amount
    )

def main():

    while True:

        print(
            "\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR ====="
        )

        print("1. Mở tài khoản mới")
        print("2. Xem thông tin & MRO")
        print("3. Giao dịch")
        print("4. Áp dụng lãi suất")
        print("5. Overloading")
        print("6. Thanh toán (Duck Typing)")
        print("7. Thoát")

        choice = input(
            "\nChọn chức năng (1-7): "
        )

        if choice == "1":
            create_account()

        elif choice == "2":
            show_info()

        elif choice == "3":
            transaction()

        elif choice == "4":
            apply_interest_menu()

        elif choice == "5":
            compare_accounts()

        elif choice == "6":
            payment_menu()

        elif choice == "7":
            print(
                "\nCảm ơn đã trải nghiệm "
                "hệ thống Vietcombank "
                "Digibank Pro Simulator!"
            )
            break

        else:
            print(
                "Lựa chọn không hợp lệ."
            )


if __name__ == "__main__":
    main()