/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   print_ptr.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/08 11:36:47 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/08 11:36:49 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "ft_printf.h"

static size_t	p_digits(unsigned long long n)
{
	size_t	digits;

	digits = 0;
	if (n == 0)
		return (1);
	while (n != 0)
	{
		digits++;
		n /= 16;
	}
	return (digits);
}

static void	put_p(unsigned long long add)
{
	static char	digits[] = "0123456789abcdef";

	if (add >= 16)
		put_p (add / 16);
	write(STDOUT_FILENO, &digits[add % 16], 1);
}

int	print_ptr(void *add)
{
	if (add == NULL)
		return (write(STDOUT_FILENO, "(nil)", 5));
	write(STDOUT_FILENO, "0x", 2);
	put_p((unsigned long long)add);
	return (p_digits((unsigned long long)add) + 2);
}
