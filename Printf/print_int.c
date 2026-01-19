/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   print_int.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <fida-sil@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/08 11:34:44 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/19 16:04:45 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "include/ft_printf.h"

static size_t	i_digits(int n)
{
	size_t	digits;

	digits = 0;
	if (n <= 0)
		digits++;
	while (n != 0)
	{
		n /= 10;
		digits++;
	}
	return (digits);
}

static void	put_i(int n)
{
	static char	digits[] = "0123456789";

	if (n > 9 || n < -9)
		put_i(n / 10);
	if (n >= 0)
		write(1, &digits[n % 10], 1);
	else if (n < 0)
		write(1, &digits[(n % 10) * -1], 1);
}

int	print_int(int n)
{
	int	len;

	if (n == INT_MIN)
		return ((write(1, "-2147483648", 11)));
	len = i_digits(n);
	if (n < 0)
		write(1, "-", 1);
	put_i(n);
	return (len);
}
