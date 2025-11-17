/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_memcpy.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/10/28 10:11:34 by fida-sil          #+#    #+#             */
/*   Updated: 2025/11/17 12:32:23 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"

void	*ft_memcpy(void *dst, const void *src, size_t n)
{
	char		*paste;
	const char	*copy;
	size_t		i;

	if (dst == NULL && src == NULL)
		return (NULL);
	paste = (char *)dst;
	copy = (const char *)src;
	i = 0;
	while (i < n)
	{
		paste[i] = copy[i];
		i++;
	}
	return (dst);
}
