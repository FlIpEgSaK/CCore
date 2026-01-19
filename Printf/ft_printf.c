/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_printf.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <fida-sil@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/08 11:36:08 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/19 16:25:36 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "include/ft_printf.h"

static int	do_conversion(char sp_ltr, va_list args)
{
	if (sp_ltr == '%')
		return (write(1, "%", 1));
	else if (sp_ltr == 'c')
	{
		ft_putchar_fd(va_arg(args, int), 1);
		return (1);
	}
	else if (sp_ltr == 's')
		return (print_str(va_arg(args, char *)));
	else if (sp_ltr == 'p')
		return (print_ptr(va_arg(args, void *)));
	else if (sp_ltr == 'd' || sp_ltr == 'i')
		return (print_int(va_arg(args, int)));
	else if (sp_ltr == 'u')
		return (print_u(va_arg(args, unsigned int)));
	else if (sp_ltr == 'x')
		return (print_h(va_arg(args, unsigned int), false));
	else if (sp_ltr == 'X')
		return (print_h(va_arg(args, unsigned int), true));
	return (0);
}

int	ft_printf(const char *fmt, ...)
{
	int		i;
	int		len;
	va_list	args;

	if (!fmt)
		return (-1);
	i = 0;
	len = 0;
	va_start(args, fmt);
	while (fmt[i])
	{
		if (fmt[i] == '%')
		{
			i++;
			if (fmt[i] == '\0')
				break ;
			len += do_conversion(fmt[i], args);
		}
		else
			len += write(1, &fmt[i], 1);
		i++;
	}
	va_end(args);
	return (len);
}

//#include <limits.h>
/*
 int	main(void)
{
	// ft_printf
	printf("--------------------\n");
	printf("Testing ft_printf...\n");
	printf("--------------------\n");
	// ft_printf("%s --> %d --> %i -->\n", "done", 42, 25);
	ft_printf("%d\n", ft_printf("%s %i %u %%\n %x %X\n", "ok", 45, UINT_MAX,
			255000, 255));

	// Original ptintf
	printf("--------------------\n");
	printf("Original printf...\n");
	printf("--------------------\n");
	// printf("%s --> %d --> %i -->\n", "done", 42, 25);
	printf("%d\n", printf("%s %i %u %%\n %x %X\n", "ok", 45, UINT_MAX, 255000,
			255));
	return (0);
} 
*/
//-- Main function test

/*
int main(void)
{
int a = 24;

ft_printf("count: %d\n", ft_printf(""));
printf("count: %d\n", printf(""));

ft_printf("count: %d\n", ft_printf("char: %c\n", 'a'));
printf("count: %d\n", printf("char: %c\n", 'a'));

ft_printf("count: %d\n", ft_printf("str: %s, %s\n", "Welcome to 42", ("null")));
printf("count: %d\n", printf("str: %s, %s\n", "Welcome to 42", ("null")));

ft_printf("count: %d\n", ft_printf("int: %d, %i\n", 42, 42));
printf("count: %d\n", printf("int: %d, %i\n", 42, 42));

ft_printf("count: %d\n", ft_printf("uint: %u\n", 109581948));
printf("count: %d\n", printf("uint: %u\n", 109581948));

ft_printf("count: %d\n", ft_printf("hex: %x, %X\n", 42, 42));
printf("count: %d\n", printf("hex: %x, %X\n", 42, 42));

ft_printf("count: %d\n", ft_printf("pointer: %p, %p\n", &a, ("null")));
printf("count: %d\n", printf("pointer: %p, %p\n", &a, ("null")));

ft_printf("count: %d\n", ft_printf("%%\n"));
printf("count: %d\n", printf("%%\n"));
}
*/
