/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   print_str.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/08 11:34:53 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/08 11:34:55 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "ft_printf.h"

int	print_str(char const *str)
{
	if (!str)
		return (write(STDOUT_FILENO, "(null)", 6));
	else
		return (write(1, str, ft_strlen(str)));
}
