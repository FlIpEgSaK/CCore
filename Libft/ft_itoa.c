/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_itoa.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <fida-sil@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/11/04 14:16:05 by fida-sil          #+#    #+#             */
/*   Updated: 2025/11/17 12:14:34 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"

static int	count_digits(long long n);
static char	*handle_zero(void);
static void	fill_number(char *res, long long nbr, int i);

char	*ft_itoa(int n)
{
	int			neg;
	int			digits;
	char		*res;
	long long	nbr;

	if (n == 0)
		return (handle_zero());
	nbr = (long long)n;
	neg = (nbr < 0);
	if (neg)
		nbr = -nbr;
	digits = count_digits(nbr);
	res = (char *)malloc(digits + neg + 1);
	if (!res)
		return (NULL);
	res[digits + neg] = '\0';
	fill_number(res, nbr, digits + neg - 1);
	if (neg)
		res[0] = '-';
	return (res);
}

static char	*handle_zero(void)
{
	char	*res;

	res = (char *)malloc(2);
	if (!res)
		return (NULL);
	res[0] = '0';
	res[1] = '\0';
	return (res);
}

static int	count_digits(long long n)
{
	int	count;

	count = 0;
	while (n > 0)
	{
		n /= 10;
		count++;
	}
	return (count);
}

static void	fill_number(char *res, long long nbr, int i)
{
	while (nbr > 0)
	{
		res[i--] = (char)('0' + (nbr % 10));
		nbr /= 10;
	}
}
