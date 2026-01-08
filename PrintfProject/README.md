# <ins>*FT_PRINTF PROJECT*</ins>

A custom implementation of the C standard library function `printf()`.

## 📋 _Description_

This project is part of the 42 school curriculum.  The goal is to recreate the `printf()` function from the C standard library, handling various format specifiers and output formatting.
> [!NOTE]
> This project does not handle the original printf() _buffer management_.

## 🎯 *Features*

`ft_printf` supports the following conversions: 

- `%c` - Print a single character
- `%s` - Print a string
- `%p` - Print a pointer address in hexadecimal format
- `%d` - Print a decimal (base 10) number
- `%i` - Print an integer in base 10
- `%u` - Print an unsigned decimal (base 10) number
- `%x` - Print a number in hexadecimal (base 16) lowercase format
- `%X` - Print a number in hexadecimal (base 16) uppercase format
- `%%` - Print a percent sign

## 🛠️ First Step

Clone the repository: 
```bash
git clone https://github.com/FlIpEgSaK/CCore.git
you will get a folder with all the files, cd into that folder if necessary until you see all the files
```

Compile the library:
```bash
make or make all
```

This will generate `libftprintf.a`, which you can link with your projects.

## 📦 Usage

Include the header in your C file:
```c
#include "ft_printf.h"
```

Compile your program with the library:
```bash
cc -Wall -Wextra -Werror -I. your_test_file.c libftprintf.a -o your_program <sub> name it as you wish NO_SPACES </sub>

```

Example usage:
```c
#include "ft_printf.h"

int main(void)
{
    ft_printf("Hello, %s!\n", "world");
    ft_printf("Number: %d\n", 42);
    ft_printf("Hexadecimal: %x\n", 255);
    ft_printf("Pointer: %p\n", &main);
    return (0);
}
```

## 📁 Project Structure

```
PrintfProject/
├── Makefile              # Build configuration
├── ft_printf.c           # Main printf implementation
├── ft_printf.h           # Header file
├── print_h.c             # Hexadecimal conversion
├── print_int.c           # Integer conversion
├── print_ptr.c           # Pointer conversion
├── print_str.c           # String printing
├── print_u.c             # Unsigned integer conversion
└── libft.h               # Libft header (dependency)
```

## 🔧 Makefile Rules

- `make` or `make all` - Compiles the library
- `make clean` - Removes object files
- `make fclean` - Removes object files and the library
- `make re` - Recompiles the entire project

## 📚 Dependence

This project requires the **Libft** library (42 project). The Makefile automatically compiles Libft from `../Libft/`.

## ⚙️ Technical Details

- Written in C
- Follows the 42 Norm coding standards
- Uses variable argument lists (`stdarg.h`)
- Returns the number of characters printed
- Handles edge cases (NULL pointers, empty strings, etc.)

## 📝 Return Value

`ft_printf` returns the total number of characters printed (excluding the null terminator), or `-1` on error (such as a NULL format string).

## 🎓 Learning Outcomes

- Understanding variadic functions in C
- Working with format specifiers and string parsing
- Memory management and buffer handling
- Building and linking static libraries
- Writing modular, maintainable code

## 👤 Author

**fida-sil** - [FlIpEgSaK](https://github.com/FlIpEgSaK)
