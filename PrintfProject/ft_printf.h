/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_printf.h                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/08 11:36:33 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/08 11:36:34 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef FT_PRINTF_H
# define FT_PRINTF_H

# include "libft.h"
# include <stdbool.h>
# include <stdarg.h>
# include <limits.h>
# include <stdio.h>

int	ft_printf(const char *fmt, ...);
int	print_ptr(void	*ptr_add);
int	print_str(char const *str);
int	print_u(unsigned int nbr);
int	print_h(unsigned int nbr, bool uppercase);
int	print_int(int n);

#endif
