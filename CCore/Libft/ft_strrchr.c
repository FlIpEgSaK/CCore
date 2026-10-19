/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_strrchr.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <fida-sil@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/11/17 13:00:51 by fida-sil          #+#    #+#             */
/*   Updated: 2025/11/17 13:01:52 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"

char	*ft_strrchr(const char *s, int c)
{
	const char		*p;
	unsigned char	uc;

	p = s + ft_strlen(s);
	uc = (unsigned char)c;
	while (p >= s)
	{
		if (*p == (unsigned char)uc)
			return ((char *)p);
		p--;
	}
	return (NULL);
}
