/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   print_u.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/08 11:34:35 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/08 11:34:37 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "ft_printf.h"

static	size_t	u_digits(unsigned int n)
{
	size_t	digits;

	digits = 0;
	if (n == 0)
		return (1);
	while (n != 0)
	{
		n /= 10;
		digits++;
	}
	return (digits);
}

void	put_u(unsigned int nbr)
{
	static char	digi[] = "0123456789";

	if (nbr > 9)
		put_u(nbr / 10);
	write(STDOUT_FILENO, &digi[nbr % 10], 1);
}

int	print_u(unsigned int nbr)
{
	put_u(nbr);
	return (u_digits(nbr));
}
