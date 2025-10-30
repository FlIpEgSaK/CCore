#include "libft.h"  // Include your header for function prototypes
#include <stdio.h>  // For printf (standard I/O)
#include <string.h> // For comparing with real functions (optional, for verification)

int main() {
    // Test ft_isalpha (should return 1 for letters, 0 otherwise)
    printf("ft_isalpha('a'): %d (expected: 1)\n", ft_isalpha('a'));
    printf("ft_isalpha('1'): %d (expected: 0)\n", ft_isalpha('1'));

    // Test ft_strlen (should return string length)
    printf("ft_strlen(\"hello\"): %zu (expected: 5)\n", ft_strlen("hello"));

    // Test ft_memset (fills memory with a value)
    char buffer[10];
    ft_memset(buffer, 'A', 5);
    buffer[5] = '\0';  // Null-terminate for printing
    printf("ft_memset result: %s (expected: AAAAA)\n", buffer);

    // Add more tests for your other functions here...
    // Example: ft_bzero, ft_memcpy, etc.

    return 0;
}
