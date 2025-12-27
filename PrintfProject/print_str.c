#include "ft_printf.h"

int	print_str(char const *str)
{
	if (!str)
		return (write(STDOUT_FILENO, "(null)", 6));
	else
		return (write(1, str, ft_strlen(str)));
}
