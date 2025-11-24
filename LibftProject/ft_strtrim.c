/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_strtrim.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/11/04 11:45:31 by fida-sil          #+#    #+#             */
/*   Updated: 2025/11/04 12:46:14 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"

static char	*substr_dup(const char *s, size_t start, size_t len);

char	*ft_strtrim(char const *s1, char const *set)
{
	size_t	i;
	size_t	s_len;
	size_t	end;

	if (!s1 || !set)
		return (NULL);
	s_len = ft_strlen(s1);
	i = 0;
	while (i < s_len && ft_strchr(set, s1[i]))
		i++;
	if (i == s_len)
		return (substr_dup("", 0, 0));
	end = s_len - 1;
	while (end > i && ft_strchr(set, s1[end]))
		end--;
	return (substr_dup(s1, i, end - i + 1));
}

static	char	*substr_dup(const char *s, size_t start, size_t len)
{
	char	*res;
	size_t	i;

	res = malloc(len + 1);
	if (!res)
		return (NULL);
	i = 0;
	while (i < len)
	{
		res[i] = s[start + i];
		i++;
	}
	res[len] = '\0';
	return (res);
}
