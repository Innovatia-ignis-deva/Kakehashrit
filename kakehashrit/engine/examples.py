"""Ready-made sample programs (same program in all three languages)."""

EXAMPLES = {
    "Hello & loops": {
        "python": '''# Hello and loops
print("Hello, Kakehashira!")
for i in range(1, 6):
    print("Square of", i, "is", i * i)
total = 0
for n in range(10):
    total += n
print("Sum 0..9 =", total)
''',
        "cpp": '''#include <iostream>
using namespace std;

int main() {
    // Hello and loops
    cout << "Hello, Kakehashira!" << endl;
    for (int i = 1; i <= 5; i++) {
        cout << "Square of " << i << " is " << i * i << endl;
    }
    int total = 0;
    for (int n = 0; n < 10; n++) {
        total += n;
    }
    cout << "Sum 0..9 = " << total << endl;
    return 0;
}
''',
        "js": '''// Hello and loops
console.log("Hello, Kakehashira!");
for (let i = 1; i <= 5; i++) {
    console.log("Square of", i, "is", i * i);
}
let total = 0;
for (let n = 0; n < 10; n++) {
    total += n;
}
console.log("Sum 0..9 =", total);
''',
    },
    "Functions (FizzBuzz & factorial)": {
        "python": '''def fizzbuzz(n):
    if n % 15 == 0:
        return "FizzBuzz"
    elif n % 3 == 0:
        return "Fizz"
    elif n % 5 == 0:
        return "Buzz"
    else:
        return str(n)

def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)

for i in range(1, 16):
    print(fizzbuzz(i))
print("5! =", factorial(5))
''',
        "cpp": '''#include <iostream>
#include <string>
using namespace std;

string fizzbuzz(int n) {
    if (n % 15 == 0) {
        return "FizzBuzz";
    } else if (n % 3 == 0) {
        return "Fizz";
    } else if (n % 5 == 0) {
        return "Buzz";
    } else {
        return to_string(n);
    }
}

int factorial(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * factorial(n - 1);
}

int main() {
    for (int i = 1; i <= 15; i++) {
        cout << fizzbuzz(i) << endl;
    }
    cout << "5! = " << factorial(5) << endl;
    return 0;
}
''',
        "js": '''function fizzbuzz(n) {
    if (n % 15 === 0) {
        return "FizzBuzz";
    } else if (n % 3 === 0) {
        return "Fizz";
    } else if (n % 5 === 0) {
        return "Buzz";
    } else {
        return String(n);
    }
}

function factorial(n) {
    if (n <= 1) {
        return 1;
    }
    return n * factorial(n - 1);
}

for (let i = 1; i <= 15; i++) {
    console.log(fizzbuzz(i));
}
console.log("5! =", factorial(5));
''',
    },
    "Lists & while loop": {
        "python": '''numbers = [5, 3, 8, 1, 9, 2]
biggest = numbers[0]
for n in numbers:
    if n > biggest:
        biggest = n
print("Biggest:", biggest)
numbers.append(10)
print("Count:", len(numbers))
i = 0
while i < len(numbers):
    if numbers[i] % 2 == 0:
        print(numbers[i], "is even")
    i += 1
''',
        "cpp": '''#include <iostream>
#include <vector>
using namespace std;

int main() {
    vector<int> numbers = {5, 3, 8, 1, 9, 2};
    int biggest = numbers[0];
    for (int n : numbers) {
        if (n > biggest) {
            biggest = n;
        }
    }
    cout << "Biggest: " << biggest << endl;
    numbers.push_back(10);
    cout << "Count: " << numbers.size() << endl;
    int i = 0;
    while (i < numbers.size()) {
        if (numbers[i] % 2 == 0) {
            cout << numbers[i] << " is even" << endl;
        }
        i++;
    }
    return 0;
}
''',
        "js": '''let numbers = [5, 3, 8, 1, 9, 2];
let biggest = numbers[0];
for (const n of numbers) {
    if (n > biggest) {
        biggest = n;
    }
}
console.log("Biggest:", biggest);
numbers.push(10);
console.log("Count:", numbers.length);
let i = 0;
while (i < numbers.length) {
    if (numbers[i] % 2 === 0) {
        console.log(numbers[i], "is even");
    }
    i++;
}
''',
    },
    "User input & conditions": {
        "stdin": "Ada\n20\n",
        "python": '''name = input("Your name: ")
age = int(input("Your age: "))
print("Hello,", name)
if age >= 18:
    print("You are an adult")
else:
    print("You are a minor")
print("Next year you will be", age + 1)
''',
        "cpp": '''#include <iostream>
#include <string>
using namespace std;

int main() {
    string name;
    int age;
    cout << "Your name: ";
    cin >> name;
    cout << "Your age: ";
    cin >> age;
    cout << "Hello, " << name << endl;
    if (age >= 18) {
        cout << "You are an adult" << endl;
    } else {
        cout << "You are a minor" << endl;
    }
    cout << "Next year you will be " << age + 1 << endl;
    return 0;
}
''',
        "js": '''let name = prompt("Your name: ");
let age = parseInt(prompt("Your age: "));
console.log("Hello,", name);
if (age >= 18) {
    console.log("You are an adult");
} else {
    console.log("You are a minor");
}
console.log("Next year you will be", age + 1);
''',
    },
    "Math & primes": {
        "python": '''import math

def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True

count = 0
for n in range(1, 30):
    if is_prime(n):
        count += 1
        print(n, "is prime")
print("Primes found:", count)
print("abs(-7) =", abs(-7), "and max(3, 9) =", max(3, 9))
''',
        "cpp": '''#include <iostream>
#include <cmath>
#include <algorithm>
using namespace std;

bool is_prime(int n) {
    if (n < 2) {
        return false;
    }
    for (int i = 2; i <= static_cast<int>(sqrt(n)); i++) {
        if (n % i == 0) {
            return false;
        }
    }
    return true;
}

int main() {
    int count = 0;
    for (int n = 1; n < 30; n++) {
        if (is_prime(n)) {
            count++;
            cout << n << " is prime" << endl;
        }
    }
    cout << "Primes found: " << count << endl;
    cout << "abs(-7) = " << abs(-7) << " and max(3, 9) = " << max(3, 9) << endl;
    return 0;
}
''',
        "js": '''function is_prime(n) {
    if (n < 2) {
        return false;
    }
    for (let i = 2; i <= Math.floor(Math.sqrt(n)); i++) {
        if (n % i === 0) {
            return false;
        }
    }
    return true;
}

let count = 0;
for (let n = 1; n < 30; n++) {
    if (is_prime(n)) {
        count++;
        console.log(n, "is prime");
    }
}
console.log("Primes found:", count);
console.log("abs(-7) =", Math.abs(-7), "and max(3, 9) =", Math.max(3, 9));
''',
    },
}
