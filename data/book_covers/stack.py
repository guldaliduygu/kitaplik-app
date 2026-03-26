class Stack:
    def __init__(self):
        self.__elements = []

    def isEmpty(self):
        return len(self.__elements) == 0

    def peek(self):
        if self.isEmpty():
            return None
        else:
            return self.__elements[len(self.__elements) - 1]

    def push(self, value):
        self.__elements.append(value)

    def pop(self):
        if self.isEmpty():
            return None
        else:
            return self.__elements.pop()

    def getSize(self):
        return len(self.__elements)


class Calculator:
    __slots__ = ('__expression', '__operands', '__operators')
    # Burada built-in bir özellik olan __slots__ kullanılarak sınıf içi özellikler private olarak tanımlanmıştır.
    # Bu, bellek kullanımını optimize eder ve sınıfın özelliklerine erişimi hızlandırır.

    def __init__(self, expression: str):
        self.__expression = expression
        self.__operands = Stack()
        self.__operators = Stack()

    def __get_precedence(self, operator): # İşlem önceliğini belirleyen özel bir metot yazdık.
        if operator in ('+', '-'):
            return 1
        if operator in ('*', '/'):
            return 2
        return 0

    def __apply_operator(self, a, b, operator): # İşlemi uygulayan özel bir metot yazdık.

        if operator == '+': return a + b
        elif operator == '-': return a - b
        elif operator == '*': return a * b
        elif operator == '/':
            if b == 0:
                raise ZeroDivisionError("Sıfıra bölme hatası.")
            else: return a / b
        else:
            raise ValueError(f"Geçersiz operatör: {operator}")

    def __resolve_parentheses(self): # Parantezleri çözmek için özel bir metot yazdık.
        while not self.__operators.isEmpty() and self.__operators.peek() != '(':
            b = self.__operands.pop()
            a = self.__operands.pop()
            op = self.__operators.pop()
            self.__operands.push(self.__apply_operator(a, b, op))
        self.__operators.pop()

    def __process_operator(self, operator): # Operatörleri işlemek için özel bir metot yazdık.
        while (not self.__operators.isEmpty() and
               self.__get_precedence(self.__operators.peek()) >= self.__get_precedence(operator)):
            b = self.__operands.pop()
            a = self.__operands.pop()
            op = self.__operators.pop()
            self.__operands.push(self.__apply_operator(a, b, op))
        self.__operators.push(operator)

    def evaluate(self): # İfadeyi değerlendiren ana metot.
        i = 0
        while i < len(self.__expression):
            ch = self.__expression[i]

            if ch == ' ':
                i += 1
                continue

            if ch.isdigit():
                value = 0
                while i < len(self.__expression) and self.__expression[i].isdigit():
                    value = value * 10 + int(self.__expression[i])
                    i += 1
                self.__operands.push(value)
                continue

            elif ch == '(':
                self.__operators.push(ch)

            elif ch == ')':
                self.__resolve_parentheses()

            elif ch in '+-*/':
                self.__process_operator(ch)

            i += 1

        while not self.__operators.isEmpty():
            b = self.__operands.pop()
            a = self.__operands.pop()
            op = self.__operators.pop()
            self.__operands.push(self.__apply_operator(a, b, op))

        return self.__operands.pop()

def main():
    while True:
        try:
            exp = input("Matematiksel bir işlem giriniz (çıkmak için 'q' yazın): ")
            if exp.lower() == 'q':
                break
            else:
                cal = Calculator(exp)
                try:
                    result = cal.evaluate()
                    print("İşlem sonucu:", result)
                except Exception as e:
                    print("İşlem çözümü gerçekleştirilemedi...:", e)
                finally:
                    print("Sıradaki işleme geçilebilir...")
        except KeyboardInterrupt:
            print("\nÇıkılıyor...")
            break
    print("Program sonlandırıldı.")

if __name__ == "__main__":
    main()