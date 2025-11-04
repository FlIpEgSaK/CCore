/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_itoa.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/11/04 14:16:05 by fida-sil          #+#    #+#             */
/*   Updated: 2025/11/04 14:43:25 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"

char *ft_itoa(int n)
{
	int	neg;
	int	i;
	int	total;
	int	digits;
	char	*res;
	long long	nbr;
	long long	tmp;

	if (n == 0)
	{
		res = (char *)malloc(2);
		if (!res)
			return (NULL);
		res[0] = '0';
		res[1] = '\0';
		return (res);
	}
	nbr = (long long)n;
	neg = (nbr < 0);
	if (neg)
		nbr = -nbr;
	tmp = nbr;
	digits = 0;
	while (tmp > 0)
	{
		tmp /= 10;
		digits++;
	}
	total = digits + (neg ? 1 : 0) + 1;
	res = (char *)malloc((size_t)total);
	if(!res)
		return (NULL);
	res[total -1] = '\0';
	i = total -2;
	while ( nbr > 0)
	{
		res[i--] = (char)('0' + (nbr % 10));
		nbr /= 10;
	}
	if (neg)
		res[0] = '-';
	return (res);
}
