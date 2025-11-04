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

char *ft_strtrim(char const *s1, char const *set)
{
	size_t	i;
	size_t	ss1_len;
	size_t	s_len;
	size_t	end;
	size_t	cp;
	char	*ss1;

	if (!s1 || !set)
		return (NULL);
	s_len = ft_strlen(s1);
	i = 0;
	while (i < s_len && ft_strchr(set, s1[i]))
		i++;
	if (i == s_len)
	{
		ss1 = malloc(1);
		if (!ss1)
			return (NULL);
		ss1[0] = '\0';
		return (ss1);
	}
	end = s_len - 1;
	while (end > i && ft_strchr(set, s1[end]))
		end--;
	ss1_len = end - i + 1;
	if (ss1_len >= (size_t)-1)
		return (NULL);
	ss1 = malloc(ss1_len + 1);
	if (!ss1)
		return (NULL);
	cp = 0;
	while (cp < ss1_len)
	{
		ss1[cp] = s1[i + cp];
		cp++;
	}
	ss1[ss1_len] = '\0';
	return (ss1);
}
