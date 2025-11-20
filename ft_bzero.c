/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_bzero.c                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/11/17 12:22:35 by fida-sil          #+#    #+#             */
/*   Updated: 2025/11/17 12:22:59 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"

void	ft_bzero(void *s, size_t n)
{
	ft_memset(s, 0, n);
}

/*
int main(void)
{
	char buff[8] = "Quartzo";
	char *s;

	s = buff;
	ft_bzero(s, 4);

	for (int i = 0; i < 8; i++)
		printf("%02x\n ", (unsigned char)buff[i]);

	return (0);
}
*/
