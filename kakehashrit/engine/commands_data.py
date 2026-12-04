"""Command / syntax reference for Python, C++ and JavaScript (powers the 'Command Reference' tab).

Each raw line:  category | command | syntax | description | example     (write a literal '|' as {OR})
"""

_PYTHON = """
Output & Input|print()|print(*objects, sep=' ', end='\\n')|Write values to the screen.|print("Hi", 42, sep="-")
Output & Input|input()|input(prompt)|Read one line of text typed by the user (always a string).|name = input("Name: ")
Output & Input|f-string|f"text {expr:format}"|Embed expressions inside a string.|print(f"Pi is {3.14159:.2f}")
Output & Input|open()|open(path, mode)|Open a file ('r', 'w', 'a', 'rb' ...). Use with 'with'.|with open("a.txt") as f: data = f.read()
Variables & Types|assignment|name = value|Create or update a variable.|x = 10
Variables & Types|multiple assignment|a, b = 1, 2|Assign several names at once (also swaps).|a, b = b, a
Variables & Types|int()|int(x)|Convert to an integer.|int("42")
Variables & Types|float()|float(x)|Convert to a decimal number.|float("3.5")
Variables & Types|str()|str(x)|Convert to text.|str(99)
Variables & Types|bool()|bool(x)|Convert to True/False.|bool(0)
Variables & Types|type()|type(x)|Get the type of a value.|type(3.0)
Variables & Types|isinstance()|isinstance(x, T)|Check if a value is of a type.|isinstance(5, int)
Operators|arithmetic|+ - * / // % **|Add, subtract, multiply, divide, floor-divide, modulo, power.|7 // 2
Operators|comparison|== != < > <= >=|Compare two values.|a >= b
Operators|logical|and  or  not|Combine conditions.|if a > 0 and b > 0:
Operators|membership|in / not in|Test if a value is inside a collection.|"a" in "cat"
Operators|identity|is / is not|Test if two names are the same object.|x is None
Operators|augmented assign|+=  -=  *=  /=  //=  %=  **=|Update a variable in place.|count += 1
Control Flow|if / elif / else|if cond:|Run code only when a condition is true.|if x > 5:\\n    print("big")
Control Flow|for|for item in iterable:|Loop over a sequence.|for c in "abc": print(c)
Control Flow|while|while cond:|Loop while a condition holds.|while n > 0: n -= 1
Control Flow|break|break|Exit the nearest loop.|if x == 3: break
Control Flow|continue|continue|Skip to the next loop iteration.|if x == 3: continue
Control Flow|pass|pass|Do nothing (placeholder).|def todo(): pass
Control Flow|match|match value: case pattern:|Structural pattern matching (3.10+).|match cmd:\\n    case "go": ...
Control Flow|ternary|a if cond else b|One-line conditional expression.|label = "even" if n % 2 == 0 else "odd"
Functions|def|def name(params):|Define a function.|def add(a, b): return a + b
Functions|return|return value|Send a value back from a function.|return x * 2
Functions|default arg|def f(x=10):|Give a parameter a default value.|def greet(name="you"):
Functions|*args / **kwargs|def f(*args, **kwargs):|Accept any number of positional / keyword arguments.|def total(*nums): return sum(nums)
Functions|lambda|lambda x: expr|Small anonymous function.|sq = lambda x: x * x
Functions|global|global name|Modify a module-level variable inside a function.|global counter
Functions|yield|yield value|Make a generator function.|def gen(): yield 1
Numbers & Math|abs()|abs(x)|Absolute value.|abs(-5)
Numbers & Math|round()|round(x, n)|Round to n decimals.|round(3.14159, 2)
Numbers & Math|min() / max()|min(a, b, ...)|Smallest / largest value.|max([3, 9, 2])
Numbers & Math|sum()|sum(iterable)|Add up all items.|sum([1, 2, 3])
Numbers & Math|pow()|pow(a, b)|a to the power b.|pow(2, 10)
Numbers & Math|divmod()|divmod(a, b)|Quotient and remainder together.|divmod(17, 5)
Numbers & Math|math.sqrt|import math; math.sqrt(x)|Square root.|math.sqrt(16)
Numbers & Math|math.floor / ceil|math.floor(x)|Round down / up.|math.ceil(2.1)
Numbers & Math|random|import random; random.randint(a, b)|Random integer between a and b.|random.randint(1, 6)
Strings|len()|len(s)|Length of a string / list / etc.|len("hello")
Strings|upper() / lower()|s.upper()|Change case.|"abc".upper()
Strings|strip()|s.strip()|Remove surrounding whitespace.|"  hi ".strip()
Strings|split()|s.split(sep)|Break a string into a list.|"a,b".split(",")
Strings|join()|sep.join(list)|Join list items into one string.|"-".join(["a", "b"])
Strings|replace()|s.replace(old, new)|Replace text.|"cat".replace("c", "b")
Strings|find()|s.find(sub)|Index of first match or -1.|"hello".find("l")
Strings|startswith()|s.startswith(prefix)|Check how a string begins.|"abc".startswith("a")
Strings|format()|"{} {}".format(a, b)|Insert values into a template.|"{} is {}".format("x", 1)
Strings|slicing|s[start:stop:step]|Take part of a string/list.|"hello"[1:4]
Lists|list literal|[a, b, c]|Create a list.|nums = [1, 2, 3]
Lists|append()|lst.append(x)|Add an item to the end.|nums.append(4)
Lists|extend()|lst.extend(other)|Add all items of another list.|nums.extend([5, 6])
Lists|insert()|lst.insert(i, x)|Insert at position i.|nums.insert(0, 9)
Lists|remove()|lst.remove(x)|Remove the first occurrence.|nums.remove(3)
Lists|pop()|lst.pop(i)|Remove and return an item.|nums.pop()
Lists|sort()|lst.sort(reverse=False)|Sort in place.|nums.sort()
Lists|sorted()|sorted(iterable)|Return a new sorted list.|sorted([3, 1, 2])
Lists|reverse()|lst.reverse()|Reverse in place.|nums.reverse()
Lists|index() / count()|lst.index(x)|Position / number of occurrences.|nums.count(2)
Lists|list comprehension|[expr for x in it if cond]|Build a list in one line.|[x*x for x in range(5)]
Lists|range()|range(start, stop, step)|Sequence of numbers.|list(range(0, 10, 2))
Lists|enumerate()|enumerate(it)|Loop with index and value.|for i, v in enumerate(nums):
Lists|zip()|zip(a, b)|Pair up items from sequences.|list(zip([1, 2], "ab"))
Dictionaries & Sets|dict literal|{key: value}|Create a dictionary.|d = {"a": 1}
Dictionaries & Sets|get()|d.get(key, default)|Read a key safely.|d.get("z", 0)
Dictionaries & Sets|keys() values() items()|d.items()|Iterate keys / values / pairs.|for k, v in d.items():
Dictionaries & Sets|update()|d.update(other)|Merge another dict.|d.update({"b": 2})
Dictionaries & Sets|del|del d[key]|Delete a key/item.|del d["a"]
Dictionaries & Sets|set|{1, 2, 3}  or  set(it)|Unique unordered items.|s = set([1, 1, 2])
Dictionaries & Sets|tuple|(a, b)|Immutable sequence.|pt = (3, 4)
Errors & Classes|try / except|try: ... except Err:|Handle errors.|try: int("x")\\nexcept ValueError: ...
Errors & Classes|raise|raise Exception(msg)|Throw an error.|raise ValueError("bad")
Errors & Classes|class|class Name:|Define a class.|class Dog:\\n    def __init__(self): ...
Errors & Classes|import|import module|Load a module.|import os
Errors & Classes|from import|from mod import name|Load specific names.|from math import pi
Errors & Classes|with|with open(f) as h:|Context manager (auto-close).|with open("a.txt") as f:
Errors & Classes|assert|assert cond, msg|Fail if a condition is false.|assert x > 0, "x must be positive"
"""

_CPP = """
Basics|#include|#include <iostream>|Pull in a header (library).|#include <vector>
Basics|using namespace|using namespace std;|Use std names without the std:: prefix.|using namespace std;
Basics|main()|int main() { ... return 0; }|Program entry point.|int main() { return 0; }
Basics|comments|// line   /* block */|Notes ignored by the compiler.|// explain code
Basics|semicolon|statement;|Every statement ends with ;|int a = 5;
Output & Input|cout|cout << a << b;|Print to the screen.|cout << "Hi" << endl;
Output & Input|endl|cout << endl;|Newline and flush.|cout << x << endl;
Output & Input|cin|cin >> x;|Read a value (stops at whitespace).|cin >> age;
Output & Input|getline()|getline(cin, str);|Read a whole line.|getline(cin, name);
Output & Input|printf|printf("%d", x);|C-style formatted print (<cstdio>).|printf("%.2f", pi);
Output & Input|setprecision|cout << fixed << setprecision(2);|Control decimals (<iomanip>).|cout << setprecision(3) << 3.14159;
Types & Variables|int|int x = 5;|Whole number.|int n = 42;
Types & Variables|double / float|double x = 2.5;|Decimal numbers.|double pi = 3.14;
Types & Variables|char|char c = 'a';|Single character.|char grade = 'A';
Types & Variables|bool|bool ok = true;|true / false.|bool done = false;
Types & Variables|string|string s = "hi";|Text (<string>).|string name = "Ada";
Types & Variables|auto|auto x = expr;|Let the compiler deduce the type.|auto y = 3.5;
Types & Variables|const|const int N = 10;|Value that cannot change.|const double G = 9.8;
Types & Variables|long long|long long big = 1e12;|Bigger integer.|long long f = 1LL << 40;
Types & Variables|size_t|size_t n = v.size();|Unsigned size / index type.|for (size_t i = 0; i < n; i++)
Types & Variables|static_cast|static_cast<T>(x)|Safe type conversion.|static_cast<double>(a) / b
Types & Variables|reference|int& r = x;|Alias of another variable.|void inc(int& n) { n++; }
Types & Variables|pointer|int* p = &x;|Address of a variable.|*p = 10;
Operators|arithmetic|+ - * / %|Math (int / int truncates).|7 / 2   // 3
Operators|comparison|== != < > <= >=|Compare values.|if (a == b)
Operators|logical|&&  {OR}{OR}  !|And, or, not.|if (a > 0 && b > 0)
Operators|increment|i++  ++i  i--|Add or subtract 1.|count++;
Operators|compound assign|+= -= *= /= %=|Update in place.|sum += x;
Operators|ternary|cond ? a : b|One-line conditional.|int m = a > b ? a : b;
Operators|bitwise|& {OR} ^ ~ << >>|Bit operations.|x << 2
Control Flow|if / else if / else|if (cond) { }|Conditional branches.|if (x > 5) { ... } else { ... }
Control Flow|for|for (init; cond; step) { }|Counted loop.|for (int i = 0; i < 5; i++)
Control Flow|range-for|for (auto x : v) { }|Loop over a container.|for (int n : nums)
Control Flow|while|while (cond) { }|Loop while true.|while (n > 0) n--;
Control Flow|do-while|do { } while (cond);|Runs at least once.|do { x++; } while (x < 5);
Control Flow|switch|switch (x) { case 1: ... break; }|Multi-way branch.|switch (day) { case 1: ... }
Control Flow|break / continue|break;  continue;|Exit loop / skip iteration.|if (i == 3) continue;
Control Flow|return|return value;|Leave a function.|return a + b;
Functions|function|type name(params) { }|Define a function.|int add(int a, int b) { return a + b; }
Functions|void|void name() { }|Function with no return value.|void hello() { cout << "hi"; }
Functions|prototype|int add(int, int);|Declare before use.|double area(double r);
Functions|default arg|void f(int x = 5)|Default parameter value.|void greet(string n = "you")
Functions|overloading|same name, different params|Several versions of a function.|int sq(int); double sq(double);
Functions|lambda|[](int x) { return x * x; }|Anonymous function.|auto f = [](int a) { return a * 2; };
Strings|length / size|s.size()  s.length()|Number of characters.|name.size()
Strings|append / +|s += "x";  s1 + s2|Join strings.|string t = a + b;
Strings|substr|s.substr(pos, len)|Part of a string.|s.substr(0, 3)
Strings|find|s.find(sub)|Index or string::npos.|s.find("lo")
Strings|to_string|to_string(n)|Number to string.|to_string(42)
Strings|stoi / stod|stoi(s)  stod(s)|String to int / double.|stoi("123")
Strings|push_back|s.push_back(c)|Add a char at the end.|s.push_back('!');
Containers|vector|vector<int> v = {1, 2, 3};|Resizable array (<vector>).|vector<string> names;
Containers|push_back|v.push_back(x)|Add to end.|v.push_back(4);
Containers|pop_back|v.pop_back()|Remove last.|v.pop_back();
Containers|size|v.size()|Number of elements.|v.size()
Containers|index / at|v[i]  v.at(i)|Access an element.|v[0]
Containers|empty / clear|v.empty()  v.clear()|Check / remove all.|if (v.empty())
Containers|insert / erase|v.insert(v.begin()+i, x)|Insert / remove at position.|v.erase(v.begin());
Containers|array|int a[5] = {1,2,3,4,5};|Fixed-size array.|int grid[3][3];
Containers|map|map<string,int> m; m["a"] = 1;|Key-value pairs (<map>).|m["x"]++;
Containers|set|set<int> s; s.insert(3);|Unique sorted items (<set>).|s.count(3)
Containers|pair|pair<int,string> p = {1, "a"};|Two values together.|p.first
Algorithms|sort|sort(v.begin(), v.end());|Sort a range (<algorithm>).|sort(v.begin(), v.end());
Algorithms|reverse|reverse(v.begin(), v.end());|Reverse a range.|reverse(s.begin(), s.end());
Algorithms|find|find(v.begin(), v.end(), x)|Search a range.|find(v.begin(), v.end(), 3) != v.end()
Algorithms|min / max|min(a, b)  max(a, b)|Smaller / larger.|max(3, 9)
Algorithms|accumulate|accumulate(v.begin(), v.end(), 0)|Sum a range (<numeric>).|accumulate(v.begin(), v.end(), 0)
Math|sqrt / pow|sqrt(x)  pow(a, b)|Root and power (<cmath>).|sqrt(16)
Math|abs / fabs|abs(x)  fabs(x)|Absolute value.|abs(-3)
Math|floor / ceil / round|floor(x)|Rounding (<cmath>).|ceil(2.1)
Math|rand / srand|rand() % 6 + 1|Random numbers (<cstdlib>).|srand(time(0));
Classes & Misc|class|class A { public: ... };|Define a class.|class Dog { public: string name; };
Classes & Misc|struct|struct P { int x, y; };|Simple data type.|P p = {1, 2};
Classes & Misc|constructor|A(int v) : val(v) { }|Initialise an object.|Dog(string n) : name(n) {}
Classes & Misc|new / delete|int* p = new int; delete p;|Manual heap memory.|delete[] arr;
Classes & Misc|try / catch|try { } catch (exception& e) { }|Error handling.|catch (...) { }
Classes & Misc|namespace|namespace n { }|Group names.|std::cout << 1;
Classes & Misc|enum|enum Color { RED, GREEN };|Named constants.|Color c = RED;
Classes & Misc|typedef / using|using ll = long long;|Type alias.|using vi = vector<int>;
"""

_JS = """
Output & Input|console.log()|console.log(a, b)|Print to the console.|console.log("Hi", 42)
Output & Input|alert()|alert(msg)|Popup message (browser).|alert("Done")
Output & Input|prompt()|prompt(msg)|Ask the user for text (browser).|let n = prompt("Name?")
Output & Input|template literal|`text ${expr}`|Embed expressions in a string.|`Total: ${a + b}`
Variables|let|let x = 5;|Block-scoped variable.|let count = 0;
Variables|const|const PI = 3.14;|Constant binding.|const n = 10;
Variables|var|var x = 5;|Old function-scoped variable.|var legacy = 1;
Variables|typeof|typeof x|Type name as a string.|typeof "a"
Variables|parseInt / parseFloat|parseInt(s)|Convert text to numbers.|parseFloat("3.5")
Variables|Number / String|Number(x)  String(x)|Convert types.|String(42)
Operators|arithmetic|+ - * / % **|Math operations.|2 ** 8
Operators|comparison|=== !== < > <= >=|Strict compare (preferred).|a === b
Operators|logical|&&  {OR}{OR}  !  ??|And, or, not, nullish fallback.|name ?? "anon"
Operators|increment|i++  i--  +=|Update values.|count++;
Operators|ternary|cond ? a : b|Inline conditional.|x > 0 ? "pos" : "neg"
Control Flow|if / else|if (c) { } else { }|Branching.|if (x > 5) { ... }
Control Flow|for|for (let i = 0; i < n; i++) { }|Counted loop.|for (let i = 0; i < 3; i++)
Control Flow|for...of|for (const x of arr) { }|Loop over values.|for (const c of "abc")
Control Flow|for...in|for (const k in obj) { }|Loop over keys.|for (const k in user)
Control Flow|while / do-while|while (c) { }|Loops.|while (n > 0) n--;
Control Flow|switch|switch (x) { case 1: break; }|Multi-way branch.|switch (d) { case 0: ... }
Control Flow|break / continue|break; continue;|Loop control.|if (x) continue;
Functions|function|function f(a, b) { }|Declare a function.|function add(a, b) { return a + b; }
Functions|arrow function|(a, b) => a + b|Short function syntax.|const sq = x => x * x;
Functions|default params|function f(a = 1) { }|Default values.|function hi(n = "you") { }
Functions|rest / spread|...args|Collect or expand items.|Math.max(...nums)
Functions|return|return value;|Send a value back.|return x;
Functions|async / await|async function f() { await p; }|Work with promises.|const r = await fetch(url);
Strings|length|s.length|Number of characters.|"abc".length
Strings|toUpperCase / toLowerCase|s.toUpperCase()|Change case.|"a".toUpperCase()
Strings|trim|s.trim()|Remove surrounding whitespace.|"  a ".trim()
Strings|split / join|s.split(",")  arr.join("-")|Convert string <-> array.|"a,b".split(",")
Strings|includes / indexOf|s.includes(x)|Search a string.|"hello".includes("ell")
Strings|slice / substring|s.slice(a, b)|Part of a string.|"hello".slice(1, 3)
Strings|replace|s.replace(a, b)|Replace text.|"cat".replace("c", "b")
Arrays|array literal|[1, 2, 3]|Create an array.|const a = [1, 2];
Arrays|push / pop|arr.push(x)  arr.pop()|Add / remove at the end.|a.push(3);
Arrays|shift / unshift|arr.shift()|Remove / add at the front.|a.unshift(0);
Arrays|length|arr.length|Number of items.|a.length
Arrays|map|arr.map(fn)|Transform every item.|[1,2].map(x => x * 2)
Arrays|filter|arr.filter(fn)|Keep matching items.|[1,2,3].filter(x => x > 1)
Arrays|reduce|arr.reduce(fn, init)|Combine into one value.|[1,2,3].reduce((s, x) => s + x, 0)
Arrays|forEach|arr.forEach(fn)|Run a function per item.|a.forEach(x => console.log(x));
Arrays|find / findIndex|arr.find(fn)|First match.|a.find(x => x > 1)
Arrays|includes / indexOf|arr.includes(x)|Membership test.|a.includes(2)
Arrays|slice / splice|arr.slice(a, b)|Copy part / edit in place.|a.splice(1, 1)
Arrays|sort / reverse|arr.sort((a, b) => a - b)|Order items.|a.reverse();
Arrays|spread|[...a, ...b]|Copy / merge arrays.|const c = [...a, 4];
Objects|object literal|{ key: value }|Create an object.|const p = { name: "A", age: 3 };
Objects|dot / bracket|obj.key  obj["key"]|Read a property.|p.name
Objects|Object.keys|Object.keys(obj)|Array of keys.|Object.entries(p)
Objects|destructuring|const { a, b } = obj;|Unpack values.|const [x, y] = [1, 2];
Objects|JSON|JSON.stringify(x)  JSON.parse(s)|Convert to / from JSON text.|JSON.parse('{"a":1}')
Math|Math.floor / ceil / round|Math.floor(x)|Rounding.|Math.round(2.5)
Math|Math.sqrt / pow|Math.sqrt(x)|Roots and powers.|Math.pow(2, 3)
Math|Math.abs / min / max|Math.max(a, b)|Common helpers.|Math.abs(-2)
Math|Math.random|Math.random()|Random 0 up to 1.|Math.floor(Math.random() * 6) + 1
Errors & Classes|try / catch|try { } catch (e) { }|Handle errors.|catch (e) { console.log(e.message); }
Errors & Classes|throw|throw new Error(msg)|Raise an error.|throw new Error("bad")
Errors & Classes|class|class A { constructor() { } }|Define a class.|class Dog { bark() {} }
Errors & Classes|import / export|import x from "./x.js"|Modules.|export const a = 1;
Errors & Classes|setTimeout|setTimeout(fn, ms)|Run later.|setTimeout(() => go(), 1000)
"""


def _parse(raw):
    rows = []
    for line in raw.strip().splitlines():
        parts = [p.strip().replace("\\n", "\n").replace("{OR}", "|") for p in line.split("|")]
        if len(parts) == 5:
            rows.append(dict(category=parts[0], command=parts[1], syntax=parts[2], description=parts[3], example=parts[4]))
    return rows


COMMANDS = {"python": _parse(_PYTHON), "cpp": _parse(_CPP), "js": _parse(_JS)}
