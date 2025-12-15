#include "ft_printf.h"

static size_t	p_digits(unsigned long long n)
{
	size_t	digits;


	digits = 0;
	if (digits == 0)
		return (1);
	while (digits != 0)
	{
		digits++;
		n /= 16;
	}
	return (digits);
}

static void put_p(unsigned long long add)
{
	static char digits[] = "0123456789abcdef";

	if(add >= 16)
		put_p(add / 16);
	write(STDOUT_FILENO, &digits[add % 16], 1);
}

int	print_ptr(void *add)
{
	if (add == NULL)
		return (write(STDOUT_FILENO, "null", 4));
	write(STDOUT_FILENO, "0X", 2);
	put_ptr((unsigned long long)add);
	return (p_digits((unsigned long long)add) + 2);
}
