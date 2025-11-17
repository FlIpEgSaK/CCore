/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_strjoin.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/11/04 10:25:49 by fida-sil          #+#    #+#             */
/*   Updated: 2025/11/17 12:18:36 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"

static char	*aljoiner(const char *s1, const char *s2, size_t len1, size_t len2)
{
	char	*jnd;
	size_t	i;

	jnd = malloc(len1 + len2 + 1);
	if (!jnd)
		return (NULL);
	i = 0;
	while (i < len1)
	{
		jnd[i] = s1[i];
		i++;
	}
	i = 0;
	while (i < len2)
	{
		jnd[len1 + i] = s2[i];
		i++;
	}
	jnd[len1 + len2] = '\0';
	return (jnd);
}

char	*ft_strjoin(char const *s1, char const *s2)
{
	size_t	len1;
	size_t	len2;

	if (s1 == NULL || s2 == NULL)
		return (NULL);
	len1 = ft_strlen(s1);
	len2 = ft_strlen(s2);
	if (len1 > SIZE_MAX - len2 -1)
		return (NULL);
	return (aljoiner(s1, s2, len1, len2));
}
