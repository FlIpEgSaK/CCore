/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_printf.h                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <fida-sil@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/08 11:36:33 by fida-sil          #+#    #+#             */
/*   Updated: 2026/01/22 12:11:03 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef FT_PRINTF_H
# define FT_PRINTF_H

# include <unistd.h>
# include <stdbool.h>
# include <stdarg.h>
# include <limits.h>
# include <stdio.h>
# include <stdint.h>
# include <stdlib.h>
# include <string.h>
# include <stddef.h>

int	ft_printf(const char *fmt, ...);
int	print_ptr(void	*ptr_add);
int	print_str(char *str);
int	print_u(unsigned int nbr);
int	print_h(unsigned int nbr, bool uppercase);
int	print_int(int n);
int	print_c(char c);

#endif
