/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_substr.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <fida-sil@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/11/17 12:02:46 by fida-sil          #+#    #+#             */
/*   Updated: 2025/11/17 12:22:05 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"

static char	*put_needle(const char *s, size_t start, size_t len)
{
	char	*p;
	size_t	i;

	p = malloc(len + 1);
	if (!p)
		return (NULL);
	i = 0;
	while (i < len)
	{
		p[i] = s[start + i];
		i++;
	}
	p[i] = '\0';
	return (p);
}

char	*ft_substr(const char *s, unsigned int start, size_t len)
{
	size_t	i;
	size_t	j;

	if (!s)
		return (NULL);
	i = ft_strlen(s);
	if ((size_t)start >= i)
		return (put_needle(s, 0, 0));
	if (len > i - (size_t)start)
		j = i - (size_t)start;
	else
		j = len;
	return (put_needle(s, (size_t)start, j));
}
