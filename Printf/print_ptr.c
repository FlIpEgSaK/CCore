/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   print_ptr.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <fida-sil@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/08 11:36:47 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/19 16:20:02 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "include/ft_printf.h"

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
	write(1, &digits[add % 16], 1);
}

int	print_ptr(void *add)
{
	if (add == NULL)
		return (write(1, "(nil)", 5));
	write(1, "0x", 2);
	put_p((unsigned long long)add);
	return (p_digits((unsigned long long)add) + 2);
}
