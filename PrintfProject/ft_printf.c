/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_printf.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/08 11:36:08 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/08 11:36:24 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "ft_printf.h"
#include "libft.h"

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
		return (print_h(va_arg(args, ssize_t), false));
	else if (sp_ltr == 'X')
		return (print_h(va_arg(args, ssize_t), true));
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
