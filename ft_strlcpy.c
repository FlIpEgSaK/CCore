/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_strlcpy.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/10/28 14:27:07 by fida-sil          #+#    #+#             */
/*   Updated: 2025/10/28 15:30:05 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"
#include <stdio.h>
#include <stddef.h>

size_t  ft_strlcpy(char *dst, const char *src, size_t dstsize)
{
	size_t	src_len;

	src_len = ft_strlen(src);

	if (src_len < dstsize)
		ft_memcpy(dst, src, src_len+1);
	else if (dstsize != 0)
	{
		ft_memcpy(dst, src, dstsize-1);
		dst[dstsize-1] = '\0';
	}
	return (src_len);
}

int	main(void)
{
	char dst[20];
	size_t len;

    // Test 1: src shorter than dstsize
    ft_memset(dst, 'X', sizeof(dst));  // Fill with 'X' to check no overflow
    len = ft_strlcpy(dst, "hello", 10);
    printf("Test 1: dst='%s', returned len=%zu (expected 'hello', 5)\n", dst, len);

    // Test 2: src exactly dstsize - 1
    ft_memset(dst, 'X', sizeof(dst));
    len = ft_strlcpy(dst, "hello", 5);
    printf("Test 2: dst='%s', returned len=%zu (expected 'hell', 5)\n", dst, len);

    // Test 3: dstsize = 0
    ft_memset(dst, 'X', sizeof(dst));
    len = ft_strlcpy(dst, "hello", 0);
    printf("Test 3: dst='%s', returned len=%zu (expected 'XXXXXXXXXXXXXXX...', 5)\n", dst, len);

    // Test 4: empty src
    ft_memset(dst, 'X', sizeof(dst));
    len = ft_strlcpy(dst, "", 10);
    printf("Test 4: dst='%s', returned len=%zu (expected '', 0)\n", dst, len);

    return 0;
}
