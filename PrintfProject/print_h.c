/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   print_h.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/08 11:34:27 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/08 11:34:30 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "ft_printf.h"

static size_t	h_digits(unsigned int n)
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

static void	put_h(unsigned int nbr, bool upper_case)
{
	static char	upper[] = "0123456789ABCDEF";
	static char	lower[] = "0123456789abcdef";

	if (nbr >= 16)
		put_h(nbr / 16, upper_case);
	if (upper_case == true)
		write(STDOUT_FILENO, &upper[nbr % 16], 1);
	else
		write(STDOUT_FILENO, &lower[nbr % 16], 1);
}

int	print_h(unsigned int nbr, bool upper_case)
{
	put_h(nbr, upper_case);
	return (h_digits(nbr));
}
