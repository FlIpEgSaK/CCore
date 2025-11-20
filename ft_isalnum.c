/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_isalnum.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/10/24 16:25:06 by fida-sil          #+#    #+#             */
/*   Updated: 2025/10/24 17:45:05 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <stdio.h>
#include "libft.h"

int	ft_isalnum(int c)
{
	if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')
		|| (c >= '0' && c <= '9'))
		return (1);
	else
		return (0);
}

/*
int	main(void)
{
	char	s = 'o';
	char	p = '*';
	int	i = '5';

	printf("%d\n", ft_isalnum((unsigned char)s));
	printf("%d\n", ft_isalnum((unsigned char)p));
	printf("%d\n", ft_isalnum((unsigned int)i));

	return (0);
}
*/
