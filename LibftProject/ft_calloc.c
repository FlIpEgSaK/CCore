/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_calloc.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <fida-sil@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/11/17 12:23:08 by fida-sil          #+#    #+#             */
/*   Updated: 2025/11/19 17:38:18 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"

void	*ft_calloc(size_t count, size_t size)
{
	unsigned char		*tmp;
	size_t				i;

	i = 0;
	if (count != 0 && size > (size_t)-1 / count)
		return (NULL);
	if (count == 0 || size == 0)
		return (malloc(0));
	tmp = malloc(count * size);
	if (!tmp)
		return (NULL);
	while (i < size * count)
	{
		tmp[i] = 0;
		i++;
	}
	return (tmp);
}

/*
int main(void)
{
	int	*arr = ft_calloc(4, sizeof(int));
	if (!arr)
	return (1);
	printf("%d\n", arr[2]);
	free(arr);
	return (0);
}
*/
