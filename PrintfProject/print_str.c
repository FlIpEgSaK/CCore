#include "ft_printf.h"

int	print_str(char const *str)
{
	if (str == NULL)
		return (write(1, "null", 4));
	else
		return (write(1, str, ft_strlen(str)));
}
