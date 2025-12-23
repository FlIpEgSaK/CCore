#ifndef FT_PRINTF_H
# define FT_PRINTF_H

# include "../LibftProject/Libft/libft.h"
# include <stdbool.h>
# include <stdarg.h>
# include <limits.h>
# include <stdio.h>

int	ft_printf(const char *, ...);
int	print_ptr(void	*ptr_add);
int	print_str(char const *str);
int	print_u(unsigned int nbr);
int	print_h(unsigned int nbr, bool uppercase);
int	print_int(int n);

#endif
