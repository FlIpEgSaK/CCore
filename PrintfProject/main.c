#include "ft_printf.h"
#include <stdio.h>
#include <limits.h>

void	test_separator(char *test_name)
{
	printf("\n========== %s ==========\n", test_name);
}

int main(void)
{
	int ret_ft;
	int ret_og;
	char *null_str = NULL;

	test_separator("BASIC TESTS");
	ret_ft = ft_printf("ft: Hello World\n");
	ret_og = printf("og: Hello World\n");
	printf("Returns -> ft: %d | og:  %d\n", ret_ft, ret_og);

	test_separator("EMPTY STRING");
	ret_ft = ft_printf("");
	ret_og = printf("");
	printf("Returns -> ft:  %d | og: %d\n", ret_ft, ret_og);

	test_separator("ONLY FORMAT");
	ret_ft = ft_printf("%d", 42);
	ret_og = printf("%d", 42);
	printf("\nReturns -> ft: %d | og:  %d\n", ret_ft, ret_og);

	test_separator("NULL STRING %s");
	ret_ft = ft_printf("ft: %s\n", null_str);
	ret_og = printf("og: %s\n", null_str);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("EMPTY STRING %s");
	ret_ft = ft_printf("ft:  '%s'\n", "");
	ret_og = printf("og:  '%s'\n", "");
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("INT_MIN");
	ret_ft = ft_printf("ft: %d\n", INT_MIN);
	ret_og = printf("og: %d\n", INT_MIN);
	printf("Returns -> ft: %d | og:  %d\n", ret_ft, ret_og);

	test_separator("INT_MAX");
	ret_ft = ft_printf("ft: %d\n", INT_MAX);
	ret_og = printf("og: %d\n", INT_MAX);
	printf("Returns -> ft: %d | og:  %d\n", ret_ft, ret_og);

	test_separator("ZERO");
	ret_ft = ft_printf("ft: %d\n", 0);
	ret_og = printf("og: %d\n", 0);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("NEGATIVE NUMBERS");
	ret_ft = ft_printf("ft: %d %d %d\n", -1, -42, INT_MIN);
	ret_og = printf("og: %d %d %d\n", -1, -42, INT_MIN);
	printf("Returns -> ft:  %d | og: %d\n", ret_ft, ret_og);

	test_separator("UNSIGNED ZERO");
	ret_ft = ft_printf("ft: %u\n", 0);
	ret_og = printf("og: %u\n", 0);
	printf("Returns -> ft: %d | og:  %d\n", ret_ft, ret_og);

	test_separator("UNSIGNED MAX");
	ret_ft = ft_printf("ft: %u\n", UINT_MAX);
	ret_og = printf("og: %u\n", UINT_MAX);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("UNSIGNED NEGATIVE (overflow)");
	ret_ft = ft_printf("ft: %u\n", -1);
	ret_og = printf("og: %u\n", -1);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("HEX LOWERCASE - 0");
	ret_ft = ft_printf("ft: %x\n", 0);
	ret_og = printf("og: %x\n", 0);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("HEX LOWERCASE - MAX");
	ret_ft = ft_printf("ft: %x\n", UINT_MAX);
	ret_og = printf("og: %x\n", UINT_MAX);
	printf("Returns -> ft:  %d | og: %d\n", ret_ft, ret_og);

	test_separator("HEX LOWERCASE - NEGATIVE");
	ret_ft = ft_printf("ft: %x\n", -1);
	ret_og = printf("og: %x\n", -1);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("HEX UPPERCASE - 0");
	ret_ft = ft_printf("ft: %X\n", 0);
	ret_og = printf("og: %X\n", 0);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("HEX UPPERCASE - MAX");
	ret_ft = ft_printf("ft: %X\n", UINT_MAX);
	ret_og = printf("og: %X\n", UINT_MAX);
	printf("Returns -> ft:  %d | og: %d\n", ret_ft, ret_og);

	test_separator("HEX UPPERCASE - LETTERS");
	ret_ft = ft_printf("ft: %X\n", 2748);
	ret_og = printf("og: %X\n", 2748);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("POINTER NULL");
	ret_ft = ft_printf("ft: %p\n", NULL);
	ret_og = printf("og: %p\n", NULL);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("POINTER VALID");
	ret_ft = ft_printf("ft: %p\n", &ret_ft);
	ret_og = printf("og: %p\n", &ret_ft);
	printf("Returns -> ft:  %d | og: %d\n", ret_ft, ret_og);

	test_separator("POINTER (void *)0");
	ret_ft = ft_printf("ft: %p\n", (void *)0);
	ret_og = printf("og: %p\n", (void *)0);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("POINTER ULONG_MAX");
	ret_ft = ft_printf("ft:  %p\n", (void *)ULONG_MAX);
	ret_og = printf("og:  %p\n", (void *)ULONG_MAX);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("POINTER -1");
	ret_ft = ft_printf("ft: %p\n", (void *)-1);
	ret_og = printf("og: %p\n", (void *)-1);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("PERCENT %%");
	ret_ft = ft_printf("ft:  %%\n");
	ret_og = printf("og: %%\n");
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("MULTIPLE PERCENT");
	ret_ft = ft_printf("ft: %%%% %%%% %%\n");
	ret_og = printf("og: %%%% %%%% %%\n");
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("MIXED - ALL FORMATS");
	ret_ft = ft_printf("ft:  %c %s %p %d %i %u %x %X %%\n", 'A', "test", &ret_ft, -42, 42, 3000000000u, 255, 255);
	ret_og = printf("og: %c %s %p %d %i %u %x %X %%\n", 'A', "test", &ret_ft, -42, 42, 3000000000u, 255, 255);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("CHAR NULL");
	ret_ft = ft_printf("ft: %c\n", '\0');
	ret_og = printf("og: %c\n", '\0');
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("CHAR SPECIAL");
	ret_ft = ft_printf("ft: %c %c %c\n", '\t', '\n', ' ');
	ret_og = printf("og: %c %c %c\n", '\t', '\n', ' ');
	printf("Returns -> ft: %d | og:  %d\n", ret_ft, ret_og);

	test_separator("MULTIPLE ZEROS");
	ret_ft = ft_printf("ft: %d %i %u %x %X\n", 0, 0, 0, 0, 0);
	ret_og = printf("og: %d %i %u %x %X\n", 0, 0, 0, 0, 0);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("LONG STRING");
	ret_ft = ft_printf("ft: %s\n", "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.");
	ret_og = printf("og:  %s\n", "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.");
	printf("Returns -> ft:  %d | og: %d\n", ret_ft, ret_og);

	test_separator("STRESS TEST - MANY ARGUMENTS");
	ret_ft = ft_printf("ft: %d %d %d %d %d %d %d %d %d %d\n", 1, 2, 3, 4, 5, 6, 7, 8, 9, 10);
	ret_og = printf("og: %d %d %d %d %d %d %d %d %d %d\n", 1, 2, 3, 4, 5, 6, 7, 8, 9, 10);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	test_separator("i vs d");
	ret_ft = ft_printf("ft: %i %d\n", INT_MIN, INT_MIN);
	ret_og = printf("og: %i %d\n", INT_MIN, INT_MIN);
	printf("Returns -> ft: %d | og: %d\n", ret_ft, ret_og);

	return (0);
}
